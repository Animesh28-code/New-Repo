# Repo Map Explorer

A small full-stack project that scans the current workspace, visualizes source-file relationships, and asks Gemini for a short explanation of any file you click.

## What it includes

- FastAPI backend in `main.py`
- React + Vite frontend in `frontend/`
- React Flow graph visualization
- Optional Gemini-powered file summaries

## Supported files

The backend scans common source files by default:

- Python: `.py`
- C/C++: `.c`, `.cpp`, `.h`, `.hpp`
- JavaScript/TypeScript: `.js`, `.jsx`, `.ts`, `.tsx`

## Setup

1. Create a Python virtual environment and install dependencies:

```bash
pip install -r requirements.txt
```

2. Set your environment variables if you want AI summaries:

```bash
set GEMINI_API_KEY=your_key_here
set TARGET_DIR=.
```

3. Start the backend:

```bash
python main.py
```

4. In a second terminal, install and run the frontend:

```bash
cd frontend
npm install
npm run dev
```

## Notes

- The backend defaults to the workspace root, so it will analyze this repository unless you override `TARGET_DIR`.
- If `GEMINI_API_KEY` is missing, the graph still works, but the file explanation endpoint returns an error.
- For local development, Vite proxies `/api` requests to the FastAPI server on port `8000`.
