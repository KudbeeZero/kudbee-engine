#!/bin/bash
# Start Kudbee monitoring dashboard with auto-reload
# Supports local, Docker, and Cloudflare Tunnel deployments

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Kudbee Lyric Diffusion Monitor"
echo "=================================="
echo ""

# Parse arguments
DEPLOYMENT_MODE="${1:-local}"
PORT="${2:-5000}"

case "$DEPLOYMENT_MODE" in
  local)
    echo "📍 Deployment: LOCAL"
    echo "🌐 Access: http://localhost:$PORT"
    echo ""
    echo "Installing dependencies..."
    pip install -q -r requirements.txt 2>/dev/null || true
    echo ""
    echo "🔄 Starting Flask server..."
    export FLASK_APP=dashboard_server.py
    export FLASK_ENV=production
    python dashboard_server.py --host 0.0.0.0 --port "$PORT"
    ;;

  docker)
    echo "📍 Deployment: DOCKER"
    echo "🌐 Access: http://localhost:$PORT"
    echo ""
    echo "🐳 Building Docker image..."
    docker-compose build
    echo ""
    echo "🚀 Starting Docker container..."
    docker-compose up -d
    echo ""
    echo "✅ Dashboard is running"
    echo "📊 View logs: docker-compose logs -f"
    echo "🛑 Stop: docker-compose down"
    ;;

  tunnel)
    echo "📍 Deployment: CLOUDFLARE TUNNEL"
    echo "⚠️  This requires:"
    echo "   1. wrangler installed (npm install -g wrangler)"
    echo "   2. Cloudflare account + domain configured"
    echo ""
    echo "Starting local dashboard..."
    pip install -q -r requirements.txt 2>/dev/null || true
    export FLASK_APP=dashboard_server.py
    export FLASK_ENV=production
    python dashboard_server.py --host 0.0.0.0 --port 5000 &
    FLASK_PID=$!
    echo "✅ Dashboard running (PID: $FLASK_PID)"
    echo ""
    echo "⏳ Waiting for startup..."
    sleep 2
    echo ""
    echo "🔗 Starting Cloudflare Tunnel..."
    echo "   Run: cloudflared tunnel create kudbee-monitor"
    echo "   Then: cloudflared tunnel route dns kudbee-monitor dashboard.yourdomain.com"
    echo "   Then: cloudflared tunnel run kudbee-monitor --url http://localhost:5000"
    wait $FLASK_PID
    ;;

  *)
    echo "❌ Unknown deployment mode: $DEPLOYMENT_MODE"
    echo ""
    echo "Usage: $0 [local|docker|tunnel] [port]"
    echo ""
    echo "Examples:"
    echo "  $0 local 5000      # Local Flask (default)"
    echo "  $0 docker 5000     # Docker container"
    echo "  $0 tunnel 5000     # Cloudflare Tunnel"
    exit 1
    ;;
esac
