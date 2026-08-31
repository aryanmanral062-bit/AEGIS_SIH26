"""
AEGIS Backend - Risk Assessment Service
"""
import logging
from typing import List, Any
from datetime import datetime, timezone
from app.database.repositories.risk_repository import RiskRepository
from app.models.risk import RiskAssessmentModel, RiskCalculateRequest
from app.schemas.response import ServiceResponse

logger = logging.getLogger(__name__)

class RiskService:
    """Service handling Hazard, Exposure, Vulnerability, and Risk calculations."""
    def __init__(self, repository: RiskRepository):
        self._repo = repository

    def _calculate_hazard(self, req: RiskCalculateRequest) -> float:
        score = 0.0
        if req.rainfall_mm > 100: score += 50
        elif req.rainfall_mm > 50: score += 20
        
        for alert in req.active_alerts:
            if "RED" in alert.upper(): score += 50
            elif "ORANGE" in alert.upper(): score += 30
            elif "YELLOW" in alert.upper(): score += 10
        
        return min(100.0, score)

    def _calculate_exposure(self, req: RiskCalculateRequest) -> float:
        score = 40.0 # Baseline placeholder
        if req.population_density:
            if req.population_density > 1000: score += 40
            elif req.population_density > 500: score += 20
        return min(100.0, score)

    def _calculate_vulnerability(self, req: RiskCalculateRequest) -> float:
        score = 30.0 # Baseline placeholder
        if req.elderly_percentage:
            if req.elderly_percentage > 15.0: score += 30
        return min(100.0, score)

    def _get_risk_level(self, score: float) -> str:
        if score <= 25: return "Low"
        elif score <= 50: return "Moderate"
        elif score <= 75: return "High"
        else: return "Critical"

    async def calculate_and_store_risk(self, req: RiskCalculateRequest) -> ServiceResponse[Any]:
        start_time = datetime.now()
        
        hazard = self._calculate_hazard(req)
        exposure = self._calculate_exposure(req)
        vulnerability = self._calculate_vulnerability(req)
        
        overall = (hazard * 0.4) + (exposure * 0.3) + (vulnerability * 0.3)
        overall = round(min(100.0, overall), 2)
        
        level = self._get_risk_level(overall)
        
        factors = []
        if hazard > 60: factors.append("High Environmental Hazard")
        if exposure > 60: factors.append("High Population Exposure")
        if vulnerability > 60: factors.append("High Demographic Vulnerability")

        model = RiskAssessmentModel(
            district=req.district,
            state=req.state,
            hazard_score=hazard,
            exposure_score=exposure,
            vulnerability_score=vulnerability,
            overall_risk_score=overall,
            risk_level=level,
            triggering_factors=factors
        )
        
        doc = model.model_dump(exclude_none=True)
        # Always insert to maintain history, never overwrite
        result_id = await self._repo.insert_one(doc)
        doc['_id'] = str(doc['_id'])
        processing_time = (datetime.now() - start_time).total_seconds()
        logger.info(f"Risk calc for {req.district}: {level} ({overall}). Time: {processing_time}s")
        
        return ServiceResponse.ok("Risk calculated successfully", data=doc)

    async def get_district_risk(self, district: str) -> ServiceResponse[List[Any]]:
        records = await self._repo.find_by_district(district)
        for r in records: r["_id"] = str(r["_id"])
        return ServiceResponse.ok("District risk retrieved", data=records)

    async def get_state_risk(self, state: str) -> ServiceResponse[List[Any]]:
        records = await self._repo.find_by_state(state)
        for r in records: r["_id"] = str(r["_id"])
        return ServiceResponse.ok("State risk retrieved", data=records)

    async def get_high_risk(self) -> ServiceResponse[List[Any]]:
        records = await self._repo.find_high_risk()
        for r in records: r["_id"] = str(r["_id"])
        return ServiceResponse.ok("High risk districts retrieved", data=records)
