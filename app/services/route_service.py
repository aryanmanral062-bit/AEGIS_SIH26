"""
AEGIS Backend - Route Service (MOCK)
"""
import logging
from typing import List
import random
from app.models.route import RouteEvaluation
from app.models.shelter import CandidateShelter

logger = logging.getLogger(__name__)

class RouteService:
    def evaluate_routes(self, source_district: str, candidates: List[CandidateShelter]) -> List[RouteEvaluation]:
        """
        Generates clearly labelled MOCK route evaluations.
        Architecture supports swapping this for Google Maps/OSM later.
        """
        logger.info(f"Generating mock route evaluations from {source_district} to {len(candidates)} shelters.")
        
        evaluations = []
        for candidate in candidates:
            # Deterministic pseudo-random mock logic based on names
            mock_distance = 5.0 + (len(candidate.shelter.name) * 2.5)
            mock_time = mock_distance * 1.5
            
            flooded = 1 if "Flood" in candidate.shelter.district else 0
            availability = 100.0 if flooded == 0 else 60.0
            status = "Clear" if availability > 80 else "Caution"
            
            evaluation = RouteEvaluation(
                source_district=source_district,
                destination_shelter_id=candidate.shelter.id,
                estimated_distance_km=round(mock_distance, 1),
                estimated_travel_time_mins=round(mock_time, 1),
                road_availability=availability,
                route_status=status,
                flood_affected_roads=flooded,
                landslide_affected_roads=0,
                temporary_closure_status=(status == "Blocked"),
                is_mock_data=True
            )
            evaluations.append(evaluation)
            
        return evaluations
