from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE


prs = Presentation()


BG_COLOR = RGBColor(245, 236, 224)
TITLE_COLOR = RGBColor(92, 64, 51)
TEXT_COLOR = RGBColor(60, 40, 30)
ACCENT_COLOR = RGBColor(160, 82, 45)


def apply_theme(slide):
    background = slide.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = BG_COLOR


def add_styled_slide(prs_obj, layout_idx, title_text):
    slide = prs_obj.slides.add_slide(prs_obj.slide_layouts[layout_idx])
    apply_theme(slide)

    if slide.shapes.title:
        title_shape = slide.shapes.title
        title_shape.text = title_text
        title_font = title_shape.text_frame.paragraphs[0].font
        title_font.color.rgb = TITLE_COLOR
        title_font.bold = True

    return slide


def add_bullet_text(slide, bullet_points, left=Inches(0.5), top=Inches(1.5), width=Inches(9), height=Inches(5)):
    tx_box = slide.shapes.add_textbox(left, top, width, height)
    tf = tx_box.text_frame
    tf.word_wrap = True

    for index, point in enumerate(bullet_points):
        paragraph = tf.add_paragraph() if index > 0 else tf.paragraphs[0]
        paragraph.text = point
        paragraph.font.size = Pt(18)
        paragraph.font.color.rgb = TEXT_COLOR
        paragraph.level = 0


slide1 = add_styled_slide(prs, 5, "1. Situation Summary")
add_bullet_text(slide1, [
    "Current dynamic pricing grew revenue by 9% but triggered a 14% drop in customer satisfaction and rising churn indicators.",
    "Leadership requires proof of sustainable unit economics and long-term customer retention for a Series D fundraise within 18 months.",
    "The analytical mandate is to recalibrate surge pricing to maximize enterprise value without eroding the platform's active rider base."
])

slide2 = add_styled_slide(prs, 5, "2. Porter's Five Forces (India Market)")
add_bullet_text(slide2, [
    "Competitive Rivalry (High): Duopolistic market structure forces platforms to match competitor surge caps.",
    "Bargaining Power of Buyers (High): Extreme multi-homing; users actively compare fares.",
    "Threat of Substitutes (High): Robust local alternatives (auto-rickshaws, metro networks) act as a strict price ceiling.",
    "Bargaining Power of Suppliers (Moderate-High): Drivers require consistent payout density.",
    "Threat of New Entrants (Low): Massive operational density requirements deter new competitors."
])

slide3 = add_styled_slide(prs, 5, "3. Key Analytical Findings")
add_bullet_text(slide3, [
    "Structural Churn Point: Multipliers >1.6x cause cancellations to spike.",
    "Data indicates margin gains are wiped out by replacement CAC."
], width=Inches(4))

chart_data = CategoryChartData()
chart_data.categories = ["1.0x Surge", "1.2x Surge", "1.4x Surge", "1.6x Surge", "1.8x Surge"]
chart_data.add_series("Cancellation Rate (%)", (5, 8, 12, 25, 38))
chart_data.add_series("Margin Margin ($)", (2, 3.5, 4.2, 4.5, 4.6))

chart = slide3.shapes.add_chart(
    XL_CHART_TYPE.COLUMN_CLUSTERED,
    Inches(4.5),
    Inches(2),
    Inches(5),
    Inches(4.5),
    chart_data,
).chart
chart.has_legend = True

slide4 = add_styled_slide(prs, 5, "4. Strategic Options Comparison")
rows, cols = 4, 4
table = slide4.shapes.add_table(rows, cols, Inches(0.5), Inches(1.5), Inches(9.0), Inches(3.0)).table

headers = ["Evaluation Dimension", "Opt 1: Calibrated Base", "Opt 2: Segmented Zones", "Opt 3: VIP Protection"]
data = [
    ["Projected Revenue", "Moderate Growth", "Optimized / Stable", "Slight Decline"],
    ["Contribution Margin", "Volatile", "Highest (Targeted)", "Moderate"],
    ["Retention Risk", "High", "Low (Protected)", "Very Low"],
]

for col_idx, text in enumerate(headers):
    cell = table.cell(0, col_idx)
    cell.text = text
    cell.fill.solid()
    cell.fill.fore_color.rgb = ACCENT_COLOR

for row_idx, row_data in enumerate(data):
    for col_idx, text in enumerate(row_data):
        table.cell(row_idx + 1, col_idx).text = text

slide5 = add_styled_slide(prs, 5, "5. Strategic Recommendation")
add_bullet_text(slide5, [
    "What: Implement Option 2 (Segmented Governance) with Option 3 (Loyalty Protection).",
    "Where: Cap surge at 1.4x in residential/transit zones; allow 1.8x in commercial districts.",
    "Why: Protects high-frequency users from structural churn while harvesting margin in inelastic zones.",
    "The Numbers: Retains 94% of peak revenue while cutting forecasted churn by 11%."
])

slide6 = add_styled_slide(prs, 5, "6. Investor & Financial Narrative")
add_bullet_text(slide6, [
    "18-Month Trajectory: Shifting to durable unit economics.",
    "LTV/CAC ratio expands significantly over the next 4 quarters."
], width=Inches(4.5))

line_data = CategoryChartData()
line_data.categories = ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6 (Series D)"]
line_data.add_series("LTV/CAC Ratio", (1.2, 1.5, 1.8, 2.3, 2.8, 3.2))

slide6.shapes.add_chart(
    XL_CHART_TYPE.LINE,
    Inches(5),
    Inches(2),
    Inches(4.5),
    Inches(4.5),
    line_data,
)

slide7 = add_styled_slide(prs, 5, "7. Implementation Considerations")

shape1 = slide7.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(0.5), Inches(2.5), Inches(2.5), Inches(1.5))
shape1.fill.solid()
shape1.fill.fore_color.rgb = ACCENT_COLOR
shape1.text_frame.text = "1. Data Engineering\nMap grid zones"

shape2 = slide7.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(3.5), Inches(2.5), Inches(2.5), Inches(1.5))
shape2.fill.solid()
shape2.fill.fore_color.rgb = ACCENT_COLOR
shape2.text_frame.text = "2. Pricing Engine\nApply 1.4x/1.8x Caps"

shape3 = slide7.shapes.add_shape(MSO_SHAPE.CHEVRON, Inches(6.5), Inches(2.5), Inches(2.5), Inches(1.5))
shape3.fill.solid()
shape3.fill.fore_color.rgb = ACCENT_COLOR
shape3.text_frame.text = "3. Risk Mitigation\nDriver Density Bonus"

add_bullet_text(slide7, [
    "Key Risk: Driver supply may migrate away from capped residential zones.",
    "Mitigation: Subsidize driver earnings in capped zones from platform take-rate without inflating rider fare."
], top=Inches(5), height=Inches(2))

slide8 = add_styled_slide(prs, 5, "8. Appendix")
add_bullet_text(slide8, [
    "Deliverable 1: SQL/Python query architecture.",
    "Deliverable 2: Price Elasticity calculation methodology and scatter plots.",
    "Deliverable 3: Unit Economics breakeven churn formulas.",
    "Deliverable 4: Simulation dashboard screenshots."
])

prs.save("Advanced_Ride_Hailing_Strategy.pptx")
print("Presentation successfully generated!")