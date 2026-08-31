"""
AEGIS Backend - Allocator Engine
"""
from typing import List
from app.relocation.schemas import PriorityGroup, ShelterAssignment, PopulationAllocation
from app.relocation.utils import calculate_remaining

class Allocator:
    def allocate_population(self, groups: List[PriorityGroup], ranked_shelters: List[dict], routes: List[dict]) -> List[ShelterAssignment]:
        """Assigns priority groups to shelters, strictly enforcing capacity limits."""
        assignments = []
        
        # Create a fast lookup for route times
        route_lookup = {r["destination_shelter_id"]: r for r in routes}
        
        # State tracker for available capacity
        available = {s["id"]: s["available_capacity"] for s in ranked_shelters}
        
        for shelter in ranked_shelters:
            sid = shelter["id"]
            if available[sid] <= 0:
                continue
                
            route = route_lookup.get(sid, {})
            travel_route = "Standard Route"
            travel_time = route.get("estimated_travel_time_mins", 0.0)
            
            allocations = []
            assigned_total = 0
            
            for group in groups:
                if group.population <= 0: continue
                if available[sid] <= 0: break
                
                allocate_count = min(group.population, available[sid])
                group.population = calculate_remaining(group.population, allocate_count)
                available[sid] -= allocate_count
                assigned_total += allocate_count
                
                allocations.append(PopulationAllocation(
                    priority_group=group.group_name,
                    allocated_count=allocate_count
                ))
                
            if assigned_total > 0:
                assignments.append(ShelterAssignment(
                    shelter_id=sid,
                    shelter_name=shelter["name"],
                    assigned_population=assigned_total,
                    expected_travel_route=travel_route,
                    estimated_travel_time_mins=travel_time,
                    allocations=allocations
                ))
                
        return assignments
