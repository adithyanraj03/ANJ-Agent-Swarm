import logging
from typing import Dict, Any

try:
    import pynvml
    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False

logger = logging.getLogger(__name__)

class GPUMonitor:
    """Monitors GPU metrics like VRAM, temperature, and power."""
    
    def __init__(self, device_id: int = 0):
        self.device_id = device_id
        if NVML_AVAILABLE:
            pynvml.nvmlInit()
            self.handle = pynvml.nvmlDeviceGetHandleByIndex(self.device_id)
        else:
            logger.warning("pynvml not available. GPU monitoring disabled.")

    def get_metrics(self) -> Dict[str, Any]:
        """Returns real-time GPU metrics."""
        if not NVML_AVAILABLE:
            return {
                "vram_used_gb": 0.0,
                "vram_total_gb": 32.0,
                "utilization_percent": 0,
                "temperature_c": 0,
                "power_draw_w": 0.0
            }
            
        mem = pynvml.nvmlDeviceGetMemoryInfo(self.handle)
        util = pynvml.nvmlDeviceGetUtilizationRates(self.handle)
        temp = pynvml.nvmlDeviceGetTemperature(self.handle, pynvml.NVML_TEMPERATURE_GPU)
        power = pynvml.nvmlDeviceGetPowerUsage(self.handle) / 1000.0  # mW to W
        
        return {
            "vram_used_gb": mem.used / (1024**3),
            "vram_total_gb": mem.total / (1024**3),
            "utilization_percent": util.gpu,
            "temperature_c": temp,
            "power_draw_w": power
        }
        
    def __del__(self):
        if NVML_AVAILABLE:
            pynvml.nvmlShutdown()
