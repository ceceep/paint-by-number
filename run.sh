#!/bin/bash
set -e
cd "$(dirname "$0")"
echo "=== Paint-by-Number Generator ==="
echo ""
echo "[1/2] Installing dependencies..."
pip3 install -q -r requirements.txt
mkdir -p jobs
echo "[2/2] Starting server on http://0.0.0.0:8000"
echo ""
echo "Open your browser to http://localhost:8000"
echo "Press Ctrl+C to stop."
echo ""
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
