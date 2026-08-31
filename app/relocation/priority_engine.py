"""
AEGIS Backend - Priority Engine
"""
from typing import List
from app.relocation.schemas import PriorityGroup

class PriorityEngine:
    def sort_groups(self, groups: List[PriorityGroup]) -> List[PriorityGroup]:
        """Sorts population groups based on highest priority (lowest integer)."""
        return sorted(groups, key=lambda g: g.priority_level)
