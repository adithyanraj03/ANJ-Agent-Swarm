import asyncio
import csv
from typing import Optional
from datetime import datetime
from pathlib import Path
from ..gpu.monitor import GPUMonitor

class MetricsCollector:
    """Collects GPU and inference metrics as time-series data."""
    
    def __init__(self, monitor: GPUMonitor, log_file: str):
        self.monitor = monitor
        self.log_file = Path(log_file)
        self.running = False
        self._task = None
        
        # Initialize CSV header
        if not self.log_file.exists():
            with open(self.log_file, "w", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["timestamp", "vram_used_gb", "utilization_percent", "temperature_c", "power_draw_w"])
                
    async def start(self):
        self.running = True
        self._task = asyncio.create_task(self._collection_loop())
        
    async def stop(self):
        self.running = False
        if self._task:
            await self._task
            
    async def _collection_loop(self):
        while self.running:
            metrics = self.monitor.get_metrics()
            
            with open(self.log_file, "a", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.utcnow().isoformat(),
                    f"{metrics['vram_used_gb']:.2f}",
                    metrics['utilization_percent'],
                    metrics['temperature_c'],
                    f"{metrics['power_draw_w']:.2f}"
                ])
                
            await asyncio.sleep(1.0)
