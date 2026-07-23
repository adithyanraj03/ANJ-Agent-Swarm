import logging
from .config import GPUConfig
from .monitor import GPUMonitor

logger = logging.getLogger(__name__)

class VRAMManager:
    """Manages the allocation of the 32GB VRAM budget."""
    
    def __init__(self, config: GPUConfig, monitor: GPUMonitor):
        self.config = config
        self.monitor = monitor
        self.allocations = {}
        
    def check_headroom(self) -> float:
        """Calculate remaining physical VRAM."""
        metrics = self.monitor.get_metrics()
        return metrics["vram_total_gb"] - metrics["vram_used_gb"]
        
    def request_allocation(self, slot_name: str) -> bool:
        """Request VRAM allocation for a model slot."""
        if slot_name not in self.config.slots:
            logger.error(f"Slot {slot_name} not found in config.")
            return False
            
        budget = self.config.slots[slot_name].vram_budget_gb
        total_allocated = sum(self.allocations.values())
        
        if total_allocated + budget > self.config.total_vram_gb:
            logger.warning(f"Cannot allocate {budget}GB for {slot_name}. Budget exceeded.")
            return False
            
        self.allocations[slot_name] = budget
        logger.info(f"Allocated {budget}GB for slot {slot_name}. Total: {sum(self.allocations.values())}GB")
        return True
        
    def release_allocation(self, slot_name: str):
        if slot_name in self.allocations:
            budget = self.allocations.pop(slot_name)
            logger.info(f"Released {budget}GB for slot {slot_name}.")
