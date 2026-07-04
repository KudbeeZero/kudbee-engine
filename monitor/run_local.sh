#!/bin/bash
# Local development runner (no Docker)

cd "$(dirname "$0")"

echo "🚀 Starting Kudbee Dashboard (local mode)..."
echo "📊 Dashboard will be available at http://localhost:5000"
echo "🔌 API endpoints at http://localhost:5000/api/metrics/*"
echo ""
echo "Press Ctrl+C to stop."
echo ""

pip install -q -r requirements.txt 2>/dev/null

export FLASK_APP=dashboard_server.py
export FLASK_ENV=production
python dashboard_server.py
