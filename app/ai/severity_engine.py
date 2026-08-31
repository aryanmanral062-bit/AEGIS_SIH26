"""
AEGIS Backend - Severity Engine
"""
from app.ai.constants import SeverityLevel, THRESHOLDS

class SeverityEngine:
    def get_severity(self, score: float) -> str:
        """Converts numerical score to standard text severity."""
        if score <= THRESHOLDS["LOW"]:
            return SeverityLevel.LOW
        elif score <= THRESHOLDS["MODERATE"]:
            return SeverityLevel.MODERATE
        elif score <= THRESHOLDS["HIGH"]:
            return SeverityLevel.HIGH
        elif score <= THRESHOLDS["SEVERE"]:
            return SeverityLevel.SEVERE
        else:
            return SeverityLevel.EXTREME
