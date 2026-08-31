"""
AEGIS Backend - Decision Engine
"""
from typing import Tuple, List
from app.ai.constants import SeverityLevel, DecisionType

class DecisionEngine:
    def generate_decision(self, severity: str) -> Tuple[str, List[str]]:
        """Maps severity to an actionable decision and standard recommendations."""
        
        if severity == SeverityLevel.LOW:
            return DecisionType.NORMAL, ["Continue standard operations."]
            
        elif severity == SeverityLevel.MODERATE:
            return DecisionType.MONITOR, [
                "Monitor situation closely.",
                "Ensure communication channels are active."
            ]
            
        elif severity == SeverityLevel.HIGH:
            return DecisionType.ISSUE_WARNING, [
                "Issue public advisories.",
                "Prepare emergency resources.",
                "Avoid non-essential travel in affected zones."
            ]
            
        elif severity == SeverityLevel.SEVERE:
            return DecisionType.HIGH_ALERT, [
                "Activate Emergency Operations Center (EOC).",
                "Deploy first responders to staging areas.",
                "Initiate localized evacuations if necessary."
            ]
            
        elif severity == SeverityLevel.EXTREME:
            return DecisionType.EVACUATION_RECOMMENDED, [
                "Issue immediate evacuation orders.",
                "Activate emergency shelters.",
                "Coordinate with NDRF and state authorities.",
                "Establish medical and supply lifelines."
            ]
            
        return DecisionType.NORMAL, ["No action required."]
