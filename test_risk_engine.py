import asyncio
from app.services.risk_service import RiskService
from app.models.risk import RiskCalculateRequest
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.database.repositories.risk_repository import RiskRepository

async def test_risk_calculation():
    print("--- Testing Risk Engine ---")
    await connect_to_mongodb()
    db = get_database()
    
    if db is not None:
        repo = RiskRepository(db)
        service = RiskService(repo)
        
        req = RiskCalculateRequest(
            district="Ernakulam",
            state="Kerala",
            rainfall_mm=120.0,
            active_alerts=["RED_FLOOD"],
            population_density=1200.0,
            elderly_percentage=16.0
        )
        
        response = await service.calculate_and_store_risk(req)
        print(f"Success: {response.success}")
        print(f"Overall Risk Score: {response.data['overall_risk_score']}")
        print(f"Risk Level: {response.data['risk_level']}")
        print(f"Triggering Factors: {response.data['triggering_factors']}")
        
        high_risk = await service.get_high_risk()
        print(f"Found {len(high_risk.data)} high/critical risk districts in DB.")
        
    await close_mongodb_connection()
    print("--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_risk_calculation())
