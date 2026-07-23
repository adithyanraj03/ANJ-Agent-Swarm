from fastapi import APIRouter
from fastapi.responses import FileResponse
from pathlib import Path
import os
import glob
import json

try:
    import pynvml
    pynvml.nvmlInit()
    HAS_NVML = True
except Exception:
    HAS_NVML = False

router = APIRouter()

@router.get("/")
async def get_index():
    static_dir = Path(__file__).parent / "static"
    return FileResponse(static_dir / "index.html")

@router.get("/api/status")
async def get_status():
    return {"status": "running"}

@router.get("/api/metrics")
async def get_metrics():
    if not HAS_NVML:
        return {
            "gpu_name": "No NVIDIA GPU Detected (Simulated Mode)",
            "memory_used_mb": 4096,
            "memory_total_mb": 32768,
            "memory_percent": 12.5,
            "utilization": 5
        }
        
    try:
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        name = pynvml.nvmlDeviceGetName(handle)
        mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        
        return {
            "gpu_name": name,
            "memory_used_mb": int(mem.used / 1024 / 1024),
            "memory_total_mb": int(mem.total / 1024 / 1024),
            "memory_percent": round((mem.used / mem.total) * 100, 1),
            "utilization": util.gpu
        }
    except Exception as e:
        return {"error": str(e)}

@router.get("/api/history")
async def get_history():
    log_dir = os.path.expanduser("~/.anj_swarm/logs")
    if not os.path.exists(log_dir):
        return {"sessions": []}
        
    files = glob.glob(f"{log_dir}/*.jsonl")
    sessions = []
    
    for f in sorted(files, key=os.path.getmtime, reverse=True):
        try:
            filename = os.path.basename(f)
            # Read first line to get session ID and timestamp
            with open(f, "r") as log_file:
                first_line = log_file.readline()
                if first_line:
                    data = json.loads(first_line)
                    session_id = data.get("session_id", filename)
                    timestamp = data.get("timestamp", "Unknown Time")
                    
                    # Count total events
                    log_file.seek(0)
                    events = sum(1 for _ in log_file)
                    
                    sessions.append({
                        "filename": filename,
                        "session_id": session_id,
                        "timestamp": timestamp,
                        "events": events
                    })
        except Exception:
            continue
    return {"sessions": sessions}

@router.get("/api/history/{filename}")
async def get_session_details(filename: str):
    log_dir = os.path.expanduser("~/.anj_swarm/logs")
    file_path = os.path.join(log_dir, filename)
    
    if not os.path.exists(file_path):
        return {"error": "File not found"}
        
    events = []
    try:
        with open(file_path, "r") as f:
            for line in f:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        return {"events": events}
    except Exception as e:
        return {"error": str(e)}
