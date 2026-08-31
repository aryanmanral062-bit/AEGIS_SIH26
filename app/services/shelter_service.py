"""
AEGIS Backend - Shelter Service
"""
import logging
from typing import List, Any
from app.database.repositories.shelter_repository import ShelterRepository
from app.models.shelter import Shelter, ShelterEvaluation, CandidateShelter
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class ShelterService:
    def __init__(self, repository: ShelterRepository):
        self._repo = repository

    async def add_shelter(self, shelter: Shelter) -> ServiceResponse[Any]:
        doc = shelter.model_dump(exclude_none=True)
        await self._repo.insert_one(doc)
        doc['_id'] = str(doc['_id'])
        return ServiceResponse.ok("Shelter added.", data=doc)

    async def get_shelters_by_district(self, district: str) -> ServiceResponse[List[Any]]:
        docs = await self._repo.find_by_district(district)
        for d in docs: d["_id"] = str(d["_id"])
        return ServiceResponse.ok("Shelters retrieved.", data=docs)

    def evaluate_shelter(self, shelter: Shelter) -> ShelterEvaluation:
        # Score Capacity
        cap_score = min(100.0, (shelter.available_capacity / 500) * 100) if shelter.capacity > 0 else 0
        
        # Score Facilities
        fac_score = 0.0
        if shelter.medical_availability: fac_score += 30.0
        if shelter.food_availability: fac_score += 20.0
        if shelter.water_availability: fac_score += 20.0
        if shelter.electricity_availability: fac_score += 15.0
        if shelter.accessibility_support: fac_score += 15.0
        
        # Status Penalty
        penalty = 0.0
        if shelter.status == "Full": penalty = 80.0
        elif shelter.status == "Closed": penalty = 100.0
        elif shelter.available_capacity <= 0: penalty = 90.0

        suitability = (cap_score * 0.4) + (fac_score * 0.6) - penalty
        suitability = max(0.0, min(100.0, suitability))

        return ShelterEvaluation(
            shelter_id=shelter.id,
            suitability_score=suitability,
            capacity_score=cap_score,
            facilities_score=fac_score,
            status_penalty=penalty
        )

    async def get_candidate_shelters(self, state: str, top_n: int = 5) -> List[CandidateShelter]:
        docs = await self._repo.find_available_shelters(state, limit=100)
        candidates = []
        for d in docs:
            d["id"] = str(d.pop("_id"))
            s = Shelter(**d)
            eval_score = self.evaluate_shelter(s)
            candidates.append(CandidateShelter(shelter=s, evaluation=eval_score, rank=0))
        
        # Sort by suitability descending
        candidates.sort(key=lambda x: x.evaluation.suitability_score, reverse=True)
        
        # Assign ranks
        for i, c in enumerate(candidates[:top_n]):
            c.rank = i + 1
            
        return candidates[:top_n]
