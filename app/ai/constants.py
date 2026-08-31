"""
AEGIS Backend - AI Engine Constants
"""

class SeverityLevel:
    LOW = "LOW"
    MODERATE = "MODERATE"
    HIGH = "HIGH"
    SEVERE = "SEVERE"
    EXTREME = "EXTREME"

class DecisionType:
    NORMAL = "Normal"
    MONITOR = "Monitor"
    ISSUE_WARNING = "Issue Warning"
    HIGH_ALERT = "High Alert"
    EMERGENCY_RESPONSE = "Emergency Response"
    EVACUATION_RECOMMENDED = "Evacuation Recommended"

# Risk Thresholds (0-100)
THRESHOLDS = {
    "LOW": 20.0,
    "MODERATE": 40.0,
    "HIGH": 60.0,
    "SEVERE": 80.0,
    "EXTREME": 100.0
}
