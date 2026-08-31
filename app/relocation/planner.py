"""
AEGIS Backend - Relocation Planner
"""
import logging
from typing import List, Dict
from app.relocation.schemas import RelocationPlan, RelocationPlanRequest, PriorityGroup
from app.relocation.priority_engine import PriorityEngine
from app.relocation.capacity_manager import CapacityManager
from app.relocation.allocator import Allocator

logger = logging.getLogger(__name__)

class RelocationPlanner:
    """Orchestrates Priority, Capacity, and Allocation logic."""
    def __init__(self):
        self.priority = PriorityEngine()
        self.allocator = Allocator()

    def generate_plan(self, request: RelocationPlanRequest, candidate_shelters: List[dict], route_evaluations: List[dict]) -> RelocationPlan:
        manager = CapacityManager()
        
        total_cap, overflow = manager.evaluate_capacity(request.total_population, candidate_shelters)
        sorted_groups = self.priority.sort_groups(request.priority_groups)
        
        # If no priority groups provided, create a general one
        if not sorted_groups and request.total_population > 0:
            sorted_groups = [PriorityGroup(group_name="General", population=request.total_population, priority_level=10)]
            
        assignments = self.allocator.allocate_population(sorted_groups, candidate_shelters, route_evaluations)
        
        successfully_allocated = sum(a.assigned_population for a in assignments)
        actual_overflow = max(0, request.total_population - successfully_allocated)
        
        confidence = 100.0 if actual_overflow == 0 else (successfully_allocated / request.total_population) * 100.0
        
        reasons = [f"Allocated {successfully_allocated} individuals across {len(assignments)} shelters."]
        if actual_overflow > 0:
            reasons.append(f"Insufficient capacity for {actual_overflow} individuals.")
            
        recommendations = ["Execute evacuation orders for assigned groups."]
        if actual_overflow > 0:
            recommendations.append("URGENT: Request mutual aid or state-level shelter expansion.")
            
        return RelocationPlan(
            district=request.district,
            state=request.state,
            total_population_to_evacuate=request.total_population,
            successfully_allocated=successfully_allocated,
            unallocated_overflow=actual_overflow,
            assigned_shelters=assignments,
            confidence_score=round(confidence, 1),
            reasons=reasons,
            recommendations=recommendations,
            capacity_warnings=manager.get_warnings()
        )
