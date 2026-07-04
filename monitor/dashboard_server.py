#!/usr/bin/env python3
"""
Kudbee Lyric Diffusion System - Live Monitoring Dashboard
Provides real-time metrics via REST API and WebSocket streaming.
Exposes agent status, training progress, GPU metrics, vector DB health.
"""

import json
import os
import subprocess
import psutil
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List
import re

from flask import Flask, jsonify, render_template, send_from_directory
from flask_cors import CORS
import requests

app = Flask(__name__)
CORS(app)

# Paths
STUDIO_ROOT = Path("/teamspace/studios/this_studio")
SERVER_ROOT = STUDIO_ROOT / "hermes-lyric-server"
AGENT_REGISTRY = STUDIO_ROOT / ".claude/agents"
METRICS_DIR = SERVER_ROOT / "metrics"
METRICS_DIR.mkdir(exist_ok=True)

# Global state
metrics_cache = {
    "timestamp": None,
    "gpu": {},
    "training": {},
    "agents": {},
    "vector_db": {},
    "server": {},
    "system": {}
}

metrics_lock = threading.Lock()


def get_gpu_metrics() -> Dict[str, Any]:
    """Fetch GPU utilization, VRAM, temperature."""
    try:
        result = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,name,memory.used,memory.total,temperature.gpu,utilization.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            line = result.stdout.strip().split('\n')[0]
            parts = [p.strip() for p in line.split(',')]
            return {
                "device": parts[1],
                "memory_used_mb": int(parts[2]),
                "memory_total_mb": int(parts[3]),
                "memory_used_percent": round((int(parts[2]) / int(parts[3])) * 100, 1),
                "temperature_c": float(parts[4]) if parts[4] else None,
                "utilization_percent": int(parts[5]) if parts[5] else 0,
                "status": "healthy"
            }
    except Exception as e:
        return {"error": str(e), "status": "unavailable"}


def get_training_progress() -> Dict[str, Any]:
    """Check training data generation and LoRA checkpoint status."""
    try:
        training_log = SERVER_ROOT / "training" / "distill" / "training_prep.log"
        lora_checkpoint = SERVER_ROOT / "training" / "adapters" / "lora_v1"

        progress = {
            "data_generation": {"status": "idle", "examples": 0, "target": 500, "cost_usd": 0},
            "lora_training": {"status": "idle", "checkpoint": None},
            "metrics": {}
        }

        # Check data generation log
        if training_log.exists():
            with open(training_log) as f:
                content = f.read()
                # Parse progress lines like "Generated 45/500 examples"
                match = re.search(r"Generated (\d+)/500", content)
                if match:
                    examples = int(match.group(1))
                    progress["data_generation"]["examples"] = examples
                    progress["data_generation"]["status"] = "running" if examples < 500 else "completed"
                    # Rough cost: Haiku $1/M in, $5/M out, ~300 tokens per example
                    progress["data_generation"]["cost_usd"] = round((examples * 300 / 1e6) * 6, 2)

        # Check LoRA checkpoint
        if lora_checkpoint.exists() and (lora_checkpoint / "adapter_config.json").exists():
            progress["lora_training"]["status"] = "ready"
            progress["lora_training"]["checkpoint"] = "lora_v1"

        return progress
    except Exception as e:
        return {"error": str(e), "status": "unavailable"}


def get_agents_status() -> Dict[str, Any]:
    """Scan agent registry and return status for all 13 agents."""
    agents = {}
    try:
        for agent_dir in sorted(AGENT_REGISTRY.glob("agent-*")):
            agent_name = agent_dir.name
            agent_md = agent_dir / "agent.md"
            memory_dir = agent_dir / "memory"

            agent_info = {
                "name": agent_name.replace("agent-", "").replace("-", "_"),
                "status": "initialized",
                "findings_count": 0,
                "last_update": None,
                "health": "green"
            }

            # Check memory layer
            if memory_dir.exists():
                findings_log = memory_dir / "findings.jsonl"
                if findings_log.exists():
                    agent_info["findings_count"] = len(findings_log.read_text().strip().split('\n'))
                    agent_info["last_update"] = datetime.fromtimestamp(
                        findings_log.stat().st_mtime
                    ).isoformat()

                metrics_json = memory_dir / "metrics.json"
                if metrics_json.exists():
                    try:
                        m = json.loads(metrics_json.read_text())
                        agent_info["health"] = m.get("health", "green")
                    except: pass

            agents[agent_info["name"]] = agent_info
    except Exception as e:
        agents["error"] = str(e)

    return agents


def get_vector_db_status() -> Dict[str, Any]:
    """Check vector DB indices and latest ingestion."""
    try:
        status_file = SERVER_ROOT / "docs" / "metrics" / "vector_db_status.md"

        db_status = {
            "indices": {
                "semantic_384d": {"status": "ready", "vectors": 0},
                "phonetic_96d": {"status": "ready", "vectors": 0},
                "structural_64d": {"status": "ready", "vectors": 0},
                "team_origin": {"status": "ready", "vectors": 0},
                "theme_cluster": {"status": "ready", "vectors": 0},
                "contradiction_graph": {"status": "ready", "vectors": 0}
            },
            "last_ingestion": None,
            "total_vectors": 0,
            "health": "green"
        }

        if status_file.exists():
            content = status_file.read_text()
            # Parse markdown status (crude parsing)
            if "Last updated" in content:
                match = re.search(r"Last updated: (.*)", content)
                if match:
                    db_status["last_ingestion"] = match.group(1).strip()

        return db_status
    except Exception as e:
        return {"error": str(e), "status": "unavailable"}


def get_server_status() -> Dict[str, Any]:
    """Check if Kudbee inference server is healthy."""
    try:
        response = requests.get("http://localhost:8000/health", timeout=2)
        if response.status_code == 200:
            return {
                "status": "healthy",
                "port": 8000,
                "uptime_minutes": 0,
                "models_loaded": 1
            }
    except:
        pass

    return {"status": "unavailable", "port": 8000}


def get_github_pr_status() -> Dict[str, Any]:
    """Check GitHub PR statuses for all branches"""
    try:
        result = subprocess.run(
            ["gh", "pr", "list", "--repo", "KudbeeZero/kudbee-music", "--json", "number,title,state,checks,reviews"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            prs = json.loads(result.stdout)
            pr_status = {
                "total_prs": len(prs),
                "open": 0,
                "draft": 0,
                "checks_passing": 0,
                "checks_failing": 0,
                "pending_review": 0,
                "prs": []
            }

            for pr in prs:
                pr_info = {
                    "number": pr.get("number"),
                    "title": pr.get("title", "")[:50],
                    "state": pr.get("state", "UNKNOWN"),
                    "checks": "passing" if all(c.get("state") == "PASS" for c in pr.get("checks", [])) else "failing" if any(c.get("state") == "FAIL" for c in pr.get("checks", [])) else "pending",
                    "review_state": "approved" if any(r.get("state") == "APPROVED" for r in pr.get("reviews", [])) else "pending" if pr.get("reviews") else "none"
                }
                pr_status["prs"].append(pr_info)

                if pr.get("state") == "OPEN":
                    pr_status["open"] += 1
                elif pr.get("state") == "DRAFT":
                    pr_status["draft"] += 1

                if pr_info["checks"] == "passing":
                    pr_status["checks_passing"] += 1
                elif pr_info["checks"] == "failing":
                    pr_status["checks_failing"] += 1

                if pr_info["review_state"] == "pending":
                    pr_status["pending_review"] += 1

            return pr_status
    except Exception as e:
        return {"error": str(e), "total_prs": 0}


def get_system_info() -> Dict[str, Any]:
    """CPU, memory, disk usage."""
    try:
        cpu_percent = psutil.cpu_percent(interval=0.1)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage("/")

        return {
            "cpu_percent": cpu_percent,
            "memory_used_gb": round(mem.used / (1024**3), 1),
            "memory_total_gb": round(mem.total / (1024**3), 1),
            "memory_percent": mem.percent,
            "disk_used_gb": round(disk.used / (1024**3), 1),
            "disk_total_gb": round(disk.total / (1024**3), 1),
            "disk_percent": disk.percent,
            "load_average": os.getloadavg()
        }
    except Exception as e:
        return {"error": str(e)}


def update_metrics():
    """Periodically update all metrics."""
    while True:
        try:
            with metrics_lock:
                metrics_cache["timestamp"] = datetime.now().isoformat()
                metrics_cache["gpu"] = get_gpu_metrics()
                metrics_cache["training"] = get_training_progress()
                metrics_cache["agents"] = get_agents_status()
                metrics_cache["vector_db"] = get_vector_db_status()
                metrics_cache["server"] = get_server_status()
                metrics_cache["system"] = get_system_info()
                metrics_cache["github_prs"] = get_github_pr_status()
        except Exception as e:
            print(f"Error updating metrics: {e}")

        time.sleep(5)  # Update every 5 seconds


# Routes
@app.route("/api/metrics", methods=["GET"])
def api_metrics():
    """Return all metrics as JSON."""
    with metrics_lock:
        return jsonify(metrics_cache)


@app.route("/api/metrics/gpu", methods=["GET"])
def api_gpu():
    with metrics_lock:
        return jsonify(metrics_cache["gpu"])


@app.route("/api/metrics/training", methods=["GET"])
def api_training():
    with metrics_lock:
        return jsonify(metrics_cache["training"])


@app.route("/api/metrics/agents", methods=["GET"])
def api_agents():
    with metrics_lock:
        return jsonify(metrics_cache["agents"])


@app.route("/api/metrics/vector-db", methods=["GET"])
def api_vector_db():
    with metrics_lock:
        return jsonify(metrics_cache["vector_db"])


@app.route("/api/metrics/server", methods=["GET"])
def api_server():
    with metrics_lock:
        return jsonify(metrics_cache["server"])


@app.route("/api/metrics/system", methods=["GET"])
def api_system():
    with metrics_lock:
        return jsonify(metrics_cache["system"])


@app.route("/api/metrics/github-prs", methods=["GET"])
def api_github_prs():
    with metrics_lock:
        return jsonify(metrics_cache.get("github_prs", {}))


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "timestamp": datetime.now().isoformat()})


@app.route("/", methods=["GET"])
def index():
    """Serve dashboard HTML."""
    return render_template("dashboard.html")


@app.route("/assets/<path:path>")
def serve_assets(path):
    """Serve static assets."""
    return send_from_directory("assets", path)


if __name__ == "__main__":
    # Start metrics update thread
    metrics_thread = threading.Thread(target=update_metrics, daemon=True)
    metrics_thread.start()

    # Give it a moment to collect initial metrics
    time.sleep(2)

    # Run Flask server
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)
