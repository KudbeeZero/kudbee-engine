# Kudbee Lyric Diffusion - Dashboard Access Links

**Live Monitoring Dashboard** for real-time system status, training progress, agent team health, and vector DB metrics.

---

## 🌐 Access Methods

### Option 1: Local Development (Recommended for initial setup)

**URL:** `http://localhost:5000`

**Start:**
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/monitor
./start_dashboard.sh local
```

**Ports:** 5000 (Flask server)

**Access:** Open browser to `http://localhost:5000`

---

### Option 2: Docker (Production-ready)

**URL:** `http://localhost:5000`

**Start:**
```bash
cd /teamspace/studios/this_studio/hermes-lyric-server/monitor
./start_dashboard.sh docker
```

**Container:** `kudbee-monitor`

**Commands:**
- View logs: `docker-compose logs -f dashboard`
- Stop: `docker-compose down`
- Restart: `docker-compose restart dashboard`

**Ports:** 5000 (mapped to host)

---

### Option 3: Cloudflare Tunnel (Remote Access)

**URL:** `https://dashboard.yourdomain.com` (after setup)

**Setup Steps:**

1. **Install Cloudflare CLI:**
   ```bash
   npm install -g wrangler
   # or
   brew install cloudflare-wrangler
   ```

2. **Authenticate:**
   ```bash
   wrangler login
   ```

3. **Create tunnel:**
   ```bash
   cloudflared tunnel create kudbee-monitor
   ```

4. **Route domain:**
   ```bash
   cloudflared tunnel route dns kudbee-monitor dashboard.yourdomain.com
   ```

5. **Start tunnel:**
   ```bash
   # Make sure local dashboard is running first
   ./start_dashboard.sh local &
   
   # Then start tunnel
   cloudflared tunnel run kudbee-monitor --url http://localhost:5000
   ```

6. **Access:** Navigate to `https://dashboard.yourdomain.com`

---

### Option 4: Using Your Registered Domain

**If you have your own domain:**

**ngrok (Easiest):**
```bash
# Install from https://ngrok.com/download
ngrok http 5000

# Get public URL: https://abc123.ngrok.io
# Share this link with anyone
```

**Your own VPS/server:**
- Point domain DNS to your server IP
- Run dashboard on port 5000
- Set up reverse proxy (nginx/Apache)
- Configure SSL with Let's Encrypt

---

## 📊 Dashboard Features

### Real-time Metrics (Updated every 5 seconds)

**System Monitoring:**
- 🎮 GPU: VRAM, temperature, utilization
- 💾 System: CPU, memory, disk usage
- 📊 Load average and resource trends

**Training Status:**
- 🚀 Data generation progress (0-500 examples)
- 💰 Cost tracking (Haiku model API spend)
- ⏱️ ETA to completion
- ✅ LoRA checkpoint readiness

**Agent Team:**
- 👥 13-agent research team status
- 📈 Findings counter (discoveries per agent)
- 🟢 Health indicators (green/yellow/red)
- ⏰ Last activity timestamps

**Infrastructure:**
- 🖥️ Inference server health
- 🔍 Vector database index status (6 indices)
- 📍 Total vectors in system
- 🔄 Last ingestion time

---

## 🔌 API Endpoints

All endpoints return JSON, no authentication required (local development).

**Base URL:** `http://localhost:5000/api`

### Metrics Endpoints

```bash
# Get all metrics
curl http://localhost:5000/api/metrics | jq

# Individual metrics
curl http://localhost:5000/api/metrics/gpu
curl http://localhost:5000/api/metrics/system
curl http://localhost:5000/api/metrics/training
curl http://localhost:5000/api/metrics/agents
curl http://localhost:5000/api/metrics/vector-db
curl http://localhost:5000/api/metrics/server

# Health check
curl http://localhost:5000/health
```

### Response Format

```json
{
  "timestamp": "2026-01-15T10:30:45.123456Z",
  "gpu": {
    "device": "NVIDIA RTX PRO 6000 Blackwell",
    "memory_used_mb": 45678,
    "memory_total_mb": 97887,
    "memory_used_percent": 46.7,
    "temperature_c": 42.5,
    "utilization_percent": 78,
    "status": "healthy"
  },
  "training": {
    "data_generation": {
      "status": "running",
      "examples": 60,
      "target": 500,
      "cost_usd": 2.14
    },
    "lora_training": {
      "status": "queued",
      "checkpoint": null
    }
  },
  "agents": {
    "pattern_linguist": {
      "name": "pattern_linguist",
      "status": "initialized",
      "findings_count": 3,
      "last_update": "2026-01-15T10:15:00Z",
      "health": "green"
    },
    ...
  },
  "vector_db": {
    "indices": { ... },
    "total_vectors": 0,
    "health": "green"
  },
  "server": {
    "status": "healthy",
    "port": 8000,
    "models_loaded": 1
  },
  "system": {
    "cpu_percent": 15.2,
    "memory_percent": 42.1,
    "disk_percent": 35.6,
    ...
  }
}
```

---

## 🔗 Dashboard Navigation

### Main Dashboard View
- **URL Path:** `/`
- **Refresh Rate:** 5 seconds (automatic)
- **Full Width:** Shows all metrics at once

### API Explorer
- **URL Path:** `/api/metrics`
- **Use Case:** Programmatic access, automation
- **Authentication:** None (local development)

### Health Check
- **URL Path:** `/health`
- **Purpose:** Verify dashboard is running
- **Response:** `{"status": "ok", "timestamp": "..."}`

---

## ⏱️ Typical Use Cases

### During Training
1. Start dashboard: `./start_dashboard.sh local`
2. Watch training progress in real-time
3. Monitor GPU VRAM and temperature
4. Track spend ($USD)
5. Wait for LoRA training to start

### Monitoring Agent Research
1. Navigate to "Research Team Status" section
2. Watch findings count grow (updates every 5 sec)
3. Click agents to see individual stats
4. Identify fastest/slowest teams

### Checking System Health
1. Look at GPU card (top-left)
2. Check system resources (CPU/memory/disk)
3. Verify inference server status
4. Confirm vector DB is ready

### Quick Health Check (API)
```bash
# Is everything running?
curl -s http://localhost:5000/api/metrics | jq '.server.status, .training.data_generation.status, .vector_db.health'

# Watch live (refresh every 2 seconds)
watch -n 2 'curl -s http://localhost:5000/api/metrics | jq ".training.data_generation.examples"'
```

---

## 🚨 Troubleshooting

### Dashboard not loading?
```bash
# Check if service is running
curl http://localhost:5000/health

# If fails, restart
./start_dashboard.sh local &

# Check logs
tail -f /tmp/dashboard.log
```

### GPU metrics showing error?
```bash
# Verify nvidia-smi works
nvidia-smi

# Check driver
nvidia-smi --version
```

### Training progress stuck?
```bash
# Check if training process is running
ps aux | grep run_training_prep

# View training log
tail -f /teamspace/studios/this_studio/hermes-lyric-server/training/distill/training_prep.log
```

### Port already in use?
```bash
# Find what's using port 5000
lsof -i :5000

# Kill process (if safe)
kill -9 <PID>

# Or use different port
./start_dashboard.sh local 8000
# Then access: http://localhost:8000
```

---

## 📈 Performance Tips

- **Use Chrome/Firefox** for best performance
- **Disable browser extensions** (can slow down updates)
- **Close other tabs** if running on limited resources
- **Refresh page** if metrics stop updating (check /health first)
- **Use API directly** if you need programmatic access (lower latency)

---

## 🔄 Keeping Links Updated

The Git Steward agent automatically:
1. Tests dashboard accessibility after deployments
2. Updates this file with latest access URLs
3. Commits changes to GitHub
4. Notifies you of new deployments

**Last Updated:** 2026-01-15 (auto)
**Deployment Mode:** Local
**Status:** ✅ Running on http://localhost:5000

---

## 📞 Support

For issues or feature requests:
1. Check troubleshooting section above
2. View Flask logs: `docker-compose logs dashboard`
3. Check system resources: `free -h`, `df -h`
4. Verify GitHub repo is up-to-date: `git pull`

---

**Dashboard Powered By:** Kudbee Lyric Diffusion System  
**Last Checked:** 2026-01-15T10:30:00Z
