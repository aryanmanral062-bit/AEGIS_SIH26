"""
AEGIS Backend - Capacity Manager
"""
from typing import List, Dict, Tuple
from app.relocation.constants import CAPACITY_WARNING_THRESHOLD

class CapacityManager:
    def __init__(self):
        self.warnings = []

    def evaluate_capacity(self, total_population: int, shelters: List[dict]) -> Tuple[int, int]:
        """Returns (total_capacity, remaining_unallocated_if_full) and generates warnings."""
        total_cap = sum(s.get("available_capacity", 0) for s in shelters)
        
        if total_population > total_cap:
            overflow = total_population - total_cap
            self.warnings.append(f"CRITICAL OVERFLOW: {overflow} individuals exceed total regional capacity.")
            return total_cap, overflow
            
        utilization = total_population / total_cap if total_cap > 0 else 1.0
        if utilization >= CAPACITY_WARNING_THRESHOLD:
            self.warnings.append(f"WARNING: Regional shelter capacity will be at {utilization*100:.1f}%.")
            
        return total_cap, 0
        
    def get_warnings(self) -> List[str]:
        return self.warnings
