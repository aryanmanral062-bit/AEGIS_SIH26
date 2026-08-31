"""
AEGIS Backend - Scoring Engine
"""
from typing import Tuple, List
from app.ai.schemas import RiskAssessmentInput
from app.ai.rules import RuleEngine
from app.ai.utils import normalize_value, safe_extract

class ScoringEngine:
    def __init__(self):
        self.rule_engine = RuleEngine()

    def calculate_score(self, data: RiskAssessmentInput) -> Tuple[float, float, List[str]]:
        """
        Calculates 0-100 score and confidence level.
        Returns: (final_score, confidence, reasons)
        """
        base_score = 0.0
        confidence = 1.0  # Starts high, drops if data is missing
        
        if not data.weather_data:
            confidence -= 0.3
        if not data.rainfall_data:
            confidence -= 0.3
        if not data.weather_data and not data.rainfall_data and not data.active_alerts:
            return 0.0, 0.0, ["Insufficient data to calculate risk"]

        # Run Rules
        rule_modifier, reasons = self.rule_engine.evaluate(data)
        
        # Combine base and modifiers
        final_score = base_score + rule_modifier
        
        # Cap between 0 and 100
        final_score = max(0.0, min(100.0, final_score))
        
        # Ensure confidence doesn't drop below 0.1 if some data exists
        confidence = max(0.1, confidence)
        
        if final_score == 0.0 and confidence > 0.0:
            reasons.append("All metrics are within normal parameters.")

        return final_score, confidence, reasons
