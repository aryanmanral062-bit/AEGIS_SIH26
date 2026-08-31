import json
from app.ai.schemas import RiskAssessmentInput
from app.ai.risk_engine import RiskEngine

def run_ai_test():
    print("\n" + "="*60)
    print("🧠 AEGIS AI RISK ASSESSMENT TEST")
    print("="*60)

    # Initialize the Engine
    engine = RiskEngine()

    print("\n[Scenario 1] Simulating Extreme Cyclone in Ernakulam...")
    extreme_data = RiskAssessmentInput(
        weather_data={"temperature": 36.0, "wind_speed": 85.0},
        rainfall_data={"actual_rainfall_mm": 130.0},
        active_alerts=[{"severity": "RED", "disaster_type": "Cyclone"}]
    )
    
    extreme_result = engine.assess_risk(extreme_data)
    
    print(f"Risk Score:   {extreme_result.risk_score}/100")
    print(f"Risk Level:   {extreme_result.risk_level}")
    print(f"Decision:     {extreme_result.decision}")
    print(f"Confidence:   {extreme_result.confidence*100}%")
    print("Reasons:")
    for r in extreme_result.reasons:
        print(f"  - {r}")
    print("Recommendations:")
    for r in extreme_result.recommendations:
        print(f"  - {r}")


    print("\n" + "-"*60)


    print("\n[Scenario 2] Simulating Normal Sunny Day in Jaipur...")
    normal_data = RiskAssessmentInput(
        weather_data={"temperature": 32.0, "wind_speed": 10.0},
        rainfall_data={"actual_rainfall_mm": 0.0},
        active_alerts=[]
    )
    
    normal_result = engine.assess_risk(normal_data)
    
    print(f"Risk Score:   {normal_result.risk_score}/100")
    print(f"Risk Level:   {normal_result.risk_level}")
    print(f"Decision:     {normal_result.decision}")
    print("Reasons:")
    for r in normal_result.reasons:
        print(f"  - {r}")

    print("\n" + "="*60 + "\n")

if __name__ == "__main__":
    run_ai_test()
