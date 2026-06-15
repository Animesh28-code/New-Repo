import os
import re
from pathlib import Path

import google.generativeai as genai
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

api_key = os.environ.get("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-1.5-flash") if api_key else None

ai_cache = {}
TARGET_DIR = Path(os.environ.get("TARGET_DIR", ".")).resolve()

SKIP_DIRS = {".git", ".venv", "venv", "env", "node_modules", "__pycache__", "dist", "build"}
SUPPORTED_EXTENSIONS = {".py", ".cpp", ".c", ".h", ".hpp", ".js", ".jsx", ".ts", ".tsx"}


def should_skip_dir(dir_name):
    lower_name = dir_name.lower()
    return lower_name in SKIP_DIRS or lower_name.startswith(".venv") or lower_name.startswith("venv")


def should_include_file(file_name):
    return Path(file_name).suffix.lower() in SUPPORTED_EXTENSIONS


def extract_dependencies(filepath, content):
    suffix = filepath.suffix.lower()

    if suffix == ".py":
        imports = re.findall(r"^(?:from\s+([\w.]+)\s+)?import\s+([\w,\s.]+)", content, re.MULTILINE)
        for module_name, imported_names in imports:
            yield module_name or imported_names.split(",")[0].strip()
        return

    if suffix in {".cpp", ".c", ".h", ".hpp"}:
        includes = re.findall(r'^#include\s+"([^"]+)"', content, re.MULTILINE)
        for include_name in includes:
            yield include_name
        return

    if suffix in {".js", ".jsx", ".ts", ".tsx"}:
        imports = re.findall(r"(?:from\s+|import\s+)(['\"])([^'\"]+)\1", content)
        for _, import_name in imports:
            yield import_name


def parse_directory(directory):
    """Scan a directory for Python files and build a lightweight repo graph."""
    directory = Path(directory).resolve()
    nodes = []
    edges = []

    for root, dirs, files in os.walk(directory):
        dirs[:] = [dir_name for dir_name in dirs if not should_skip_dir(dir_name)]

        relative_root = Path(root).resolve()
        if any(should_skip_dir(part) for part in relative_root.parts):
            continue

        for file_name in files:
            if not should_include_file(file_name):
                continue

            filepath = Path(root) / file_name
            node_id = filepath.resolve().as_posix()
            relative_path = filepath.relative_to(directory).as_posix()

            with filepath.open("r", encoding="utf-8") as file_handle:
                content = file_handle.read()

            loc = len(content.splitlines())

            for target in extract_dependencies(filepath, content):
                edges.append(
                    {
                        "id": f"e_{node_id}_{target}",
                        "source": node_id,
                        "target": target,
                    }
                )

            nodes.append(
                {
                    "id": node_id,
                    "position": {"x": 0, "y": 0},
                    "data": {
                        "label": relative_path,
                        "loc": loc,
                        "filepath": str(filepath),
                        "kind": filepath.suffix.lstrip(".").lower() or "file",
                    },
                }
            )

    return {"nodes": nodes, "edges": edges}


@app.get("/api/repo-map")
def get_repo_map():
    if not TARGET_DIR.exists():
        raise HTTPException(status_code=404, detail="Target directory not found.")

    return parse_directory(TARGET_DIR)


@app.post("/api/explain")
def explain_file(filepath: str = Query(...)):
    if filepath in ai_cache:
        return {"explanation": ai_cache[filepath], "cached": True}

    if not model:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY is not configured.")

    try:
        with open(filepath, "r", encoding="utf-8") as file_handle:
            code = file_handle.read()

        prompt = f"Explain what this code does in 3 simple sentences:\n\n{code[:2000]}"
        response = model.generate_content(prompt)

        explanation = response.text
        ai_cache[filepath] = explanation

        return {"explanation": explanation, "cached": False}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)