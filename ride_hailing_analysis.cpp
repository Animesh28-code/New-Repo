#include <algorithm>
#include <cctype>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

using namespace std;

typedef tuple<string, string, string, double> GroupKey;

struct AggregatedMetrics {
    int total_requests = 0;
    int completed_rides = 0;
    int cancelled_rides = 0;
    int high_churn_users = 0;
    double total_satisfaction = 0.0;
    int satisfaction_count = 0;
};

static string trim(const string& value) {
    size_t start = 0;
    while (start < value.size() && isspace(static_cast<unsigned char>(value[start]))) {
        ++start;
    }

    size_t end = value.size();
    while (end > start && isspace(static_cast<unsigned char>(value[end - 1]))) {
        --end;
    }

    return value.substr(start, end - start);
}

static string to_lower(string value) {
    transform(value.begin(), value.end(), value.begin(), [](unsigned char ch) {
        return static_cast<char>(tolower(ch));
    });
    return value;
}

static vector<string> split_csv_line(const string& line) {
    vector<string> fields;
    string field;
    bool in_quotes = false;

    for (size_t index = 0; index < line.size(); ++index) {
        char ch = line[index];

        if (ch == '"') {
            if (in_quotes && index + 1 < line.size() && line[index + 1] == '"') {
                field.push_back('"');
                ++index;
            } else {
                in_quotes = !in_quotes;
            }
        } else if (ch == ',' && !in_quotes) {
            fields.push_back(trim(field));
            field.clear();
        } else {
            field.push_back(ch);
        }
    }

    fields.push_back(trim(field));
    return fields;
}

static int parse_hour(const string& timestamp) {
    string value = trim(timestamp);
    if (value.size() >= 13 && isdigit(static_cast<unsigned char>(value[11])) && isdigit(static_cast<unsigned char>(value[12]))) {
        return stoi(value.substr(11, 2));
    }

    size_t colon = value.find(':');
    if (colon != string::npos && colon >= 2) {
        return stoi(value.substr(colon - 2, 2));
    }

    return -1;
}

static string time_segment_from_hour(int hour) {
    if (hour >= 7 && hour < 10) {
        return "Morning Peak";
    }
    if (hour >= 17 && hour < 20) {
        return "Evening Peak";
    }
    if (hour >= 10 && hour < 17) {
        return "Midday";
    }
    return "Off Peak";
}

static double normalize_surge(double surge) {
    return round(surge * 10.0) / 10.0;
}

static int find_column(const vector<string>& headers, initializer_list<string> candidates) {
    for (const string& candidate : candidates) {
        string normalized_candidate = to_lower(candidate);
        for (size_t index = 0; index < headers.size(); ++index) {
            if (to_lower(trim(headers[index])) == normalized_candidate) {
                return static_cast<int>(index);
            }
        }
    }

    return -1;
}

int main() {
    ifstream file("ride_hailing_data.csv");
    if (!file.is_open()) {
        cerr << "Error: could not open ride_hailing_data.csv" << endl;
        return 1;
    }

    string header_line;
    if (!getline(file, header_line)) {
        cerr << "Error: CSV file is empty" << endl;
        return 1;
    }

    vector<string> headers = split_csv_line(header_line);
    int city_col = find_column(headers, {"city"});
    int zone_col = find_column(headers, {"zone", "area"});
    int timestamp_col = find_column(headers, {"timestamp", "trip_timestamp", "ride_timestamp"});
    int surge_col = find_column(headers, {"surge", "surge_multiplier", "surge_price"});
    int status_col = find_column(headers, {"status", "ride_status"});
    int satisfaction_col = find_column(headers, {"satisfaction", "customer_satisfaction"});
    int churn_col = find_column(headers, {"churn_risk", "churn", "user_churn_risk"});

    if (city_col < 0 || zone_col < 0 || timestamp_col < 0 || surge_col < 0 || status_col < 0 || satisfaction_col < 0 || churn_col < 0) {
        cerr << "Error: CSV header is missing one or more required columns." << endl;
        cerr << "Expected columns for city, zone, timestamp, surge, status, satisfaction, and churn risk." << endl;
        return 1;
    }

    map<GroupKey, AggregatedMetrics> demand_patterns;
    string line;

    while (getline(file, line)) {
        if (trim(line).empty()) {
            continue;
        }

        vector<string> columns = split_csv_line(line);
        size_t required_index = static_cast<size_t>(max({city_col, zone_col, timestamp_col, surge_col, status_col, satisfaction_col, churn_col}));
        if (columns.size() <= required_index) {
            continue;
        }

        string city = trim(columns[city_col]);
        string zone = trim(columns[zone_col]);
        string timestamp = trim(columns[timestamp_col]);
        string status = trim(columns[status_col]);
        string satisfaction_str = trim(columns[satisfaction_col]);
        string churn_risk = trim(columns[churn_col]);
        string surge_str = trim(columns[surge_col]);

        int hour = parse_hour(timestamp);
        string time_segment = hour >= 0 ? time_segment_from_hour(hour) : "Unknown";

        double surge = 1.0;
        if (!surge_str.empty()) {
            try {
                surge = normalize_surge(stod(surge_str));
            } catch (const exception&) {
                surge = 1.0;
            }
        }

        GroupKey key = make_tuple(city, zone, time_segment, surge);
        AggregatedMetrics& metrics = demand_patterns[key];

        metrics.total_requests++;

        string normalized_status = to_lower(status);
        if (normalized_status == "completed") {
            metrics.completed_rides++;
        } else if (normalized_status == "cancelled" || normalized_status == "canceled") {
            metrics.cancelled_rides++;
        }

        if (to_lower(churn_risk) == "high") {
            metrics.high_churn_users++;
        }

        if (!satisfaction_str.empty()) {
            try {
                metrics.total_satisfaction += stod(satisfaction_str);
                metrics.satisfaction_count++;
            } catch (const exception&) {
                // Ignore malformed satisfaction values.
            }
        }
    }

    cout << fixed << setprecision(2);
    cout << "Zone | Surge | Cancel Rate | Avg Satisfaction | High Churn %" << endl;
    cout << "-------------------------------------------------------------" << endl;

    for (const auto& entry : demand_patterns) {
        const GroupKey& key = entry.first;
        const AggregatedMetrics& metrics = entry.second;

        double cancel_rate = metrics.total_requests > 0
            ? static_cast<double>(metrics.cancelled_rides) / metrics.total_requests * 100.0
            : 0.0;

        double avg_satisfaction = metrics.satisfaction_count > 0
            ? metrics.total_satisfaction / metrics.satisfaction_count
            : 0.0;

        double churn_rate = metrics.total_requests > 0
            ? static_cast<double>(metrics.high_churn_users) / metrics.total_requests * 100.0
            : 0.0;

        cout << get<1>(key) << "\t| "
             << get<3>(key) << "\t| "
             << cancel_rate << "%\t| "
             << avg_satisfaction << "\t\t| "
             << churn_rate << "%" << endl;
    }

    return 0;
}