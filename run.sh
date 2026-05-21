#!/usr/bin/env bash
set -euo pipefail
python -m uvicorn app.api.main:app --host "${API_HOST:-0.0.0.0}" --port "${API_PORT:-8000}" &
streamlit run app/frontend/streamlit_app.py --server.port "${WEB_PORT:-8501}" --server.address "${WEB_HOST:-0.0.0.0}"
