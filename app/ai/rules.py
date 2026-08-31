"""
AEGIS Backend - AI Rule Engine
Stores deterministic logic for SIH MVP.
Easily extensible for future ML rule integration.
"""
from typing import List, Tuple
from app.ai.schemas import RiskAssessmentInput
from app.ai.utils import safe_extract

class RuleEngine:
    def evaluate(self, data: RiskAssessmentInput) -> Tuple[float, List[str]]:
        """
        Evaluates input against standard rules.
        Returns: (score_modifier, list of triggered reasons)
        """
        modifier = 0.0
        reasons = []

        # Weather Rules
        temp = safe_extract(data.weather_data, "temperature")
        wind = safe_extract(data.weather_data, "wind_speed")
        
        if temp > 40.0:
            modifier += 15.0
            reasons.append("Extreme heat detected (>40C)")
        elif temp > 35.0:
            modifier += 5.0
            reasons.append("High temperature detected")

        if wind > 60.0:
            modifier += 25.0
            reasons.append("Dangerous wind speeds detected (>60km/h)")

        # Rainfall Rules
        rain = safe_extract(data.rainfall_data, "actual_rainfall_mm")
        if rain > 64.5:
            modifier += 20.0
            reasons.append("Heavy rainfall threshold exceeded (>64.5mm)")
        if rain > 115.5:
            modifier += 20.0  # Additive, so total 40 for very heavy
            reasons.append("Very heavy rainfall threshold exceeded (>115.5mm)")

        # Alert Rules
        for alert in data.active_alerts:
            severity = alert.get("severity", "").upper()
            alert_type = alert.get("type", alert.get("disaster_type", "Unknown"))
            if severity == "RED":
                modifier += 50.0
                reasons.append(f"Active RED alert issued for {alert_type}")
            elif severity == "ORANGE":
                modifier += 30.0
                reasons.append(f"Active ORANGE alert issued for {alert_type}")
            elif severity == "YELLOW":
                modifier += 15.0
                reasons.append(f"Active YELLOW alert issued for {alert_type}")

        return modifier, reasons
