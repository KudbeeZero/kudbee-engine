# Kudbee Dashboard Deployment Guide

## Option 1: Local Development (No Docker)

**Fastest way to get started:**

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/monitor
chmod +x run_local.sh
./run_local.sh
```

Dashboard will be available at: **http://localhost:5000**

## Option 2: Docker (Recommended for Production)

**Build and run with Docker:**

```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/monitor
docker-compose up --build -d
```

Dashboard will be available at: **http://localhost:5000**

To stop: `docker-compose down`

## Option 3: Cloudflare Tunnel (Remote Access)

**Prerequisites:**
1. Install Cloudflare CLI: `npm install -g wrangler` or `brew install cloudflare-wrangler`
2. Authenticate: `wrangler login`
3. Have a domain registered with Cloudflare (or use a free one)

**Setup:**

### Step 1: Start dashboard locally
```bash
./run_local.sh &  # Runs in background
```

### Step 2: Create tunnel config
```bash
# Create config directory
mkdir -p ~/.cloudflare-wrangler

# Create wrangler.toml
cat > wrangler.toml << 'EOF'
name = "kudbee-monitor"
type = "javascript"

[routes]
pattern = "dashboard.yourdomain.com/*"
zone_name = "yourdomain.com"

[env.production]
routes = [
  { pattern = "dashboard.yourdomain.com/*", zone_name = "yourdomain.com" }
]
EOF
```

### Step 3: Start tunnel
```bash
wrangler publish
# or use cloudflared directly:
# cloudflared tunnel create kudbee-monitor
# cloudflared tunnel route dns kudbee-monitor dashboard.yourdomain.com
# cloudflared tunnel run kudbee-monitor --url http://localhost:5000
```

### Step 4: Access remotely
Navigate to: **https://dashboard.yourdomain.com**

## Option 4: Using Your Registered Domain

**If you have a registered domain:**

1. **With ngrok (easiest):**
   ```bash
   # Install: https://ngrok.com/download
   ngrok http 5000
   # Get public URL, e.g.: https://abc123.ngrok.io
   ```

2. **With your own domain + reverse proxy:**
   - Point domain DNS to your Lightning Studio IP
   - Configure nginx/Apache reverse proxy to localhost:5000
   - Set up SSL with Let's Encrypt

## API Endpoints

All endpoints return JSON:

- `/api/metrics` — Full metrics dump
- `/api/metrics/gpu` — GPU status only
- `/api/metrics/training` — Training progress
- `/api/metrics/agents` — Agent team status
- `/api/metrics/vector-db` — Vector DB indices
- `/api/metrics/server` — Inference server status
- `/api/metrics/system` — CPU/memory/disk

**Example:**
```bash
curl http://localhost:5000/api/metrics | jq
```

## Monitoring Dashboard Features

### Real-time Metrics (updated every 5 seconds)
- **GPU:** VRAM, temperature, utilization
- **System:** CPU, memory, disk usage
- **Training:** Data generation progress, cost tracking
- **Server:** Inference API health
- **Vector DB:** Index status, vector count
- **Agents:** 13-agent team status, findings count

### Color-coded Health Indicators
- 🟢 **Green:** Healthy, running normally
- 🟡 **Yellow:** Running but monitor, queued
- 🔴 **Red:** Error or unavailable

## Troubleshooting

### Dashboard not loading?
```bash
# Check if service is running
curl http://localhost:5000/health

# View logs
docker-compose logs -f dashboard  # (if using Docker)
# or check Flask output (if local)
```

### GPU metrics showing error?
```bash
# Verify nvidia-smi works
nvidia-smi

# Check Flask logs for permission issues
```

### Training progress stuck?
```bash
# Check if training process is running
ps aux | grep run_training_prep

# Check logs
tail -f /teamspace/studios/this_studio/hermes-lyric-server/training/distill/training_prep.log
```

## Performance Notes

- Dashboard updates every 5 seconds (configurable in HTML)
- Metrics collection runs in background thread (non-blocking)
- GPU queries cached for 5 seconds to avoid overwhelming nvidia-smi
- Designed for stable 60% CPU usage or less

---

**Next Steps:**
1. Choose deployment option (local/Docker/tunnel)
2. Start dashboard
3. Access at http://localhost:5000 (or remote URL)
4. Monitor training progress in real-time
5. Use API endpoints for automation/alerts
