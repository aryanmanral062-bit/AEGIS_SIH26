import asyncio
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.api.dependencies.reassessment import get_plan_version_repository
from app.reassessment.reassessment_engine import ReassessmentEngine
from app.database.repositories.relocation_repository import RelocationRepository

async def test_module_10():
    print("--- Testing Dynamic Reassessment Engine ---")
    await connect_to_mongodb()
    db = get_database()
    
    if db is not None:
        plan_repo = RelocationRepository(db)
        version_repo = get_plan_version_repository(db)
        engine = ReassessmentEngine(version_repo)
        
        # We need a mock plan to test with
        mock_plan = {
            "_id": "mocked_plan_123",
            "district": "Ernakulam",
            "assigned_shelters": [
                {"shelter_id": "shelter_A", "assigned_population": 400},
                {"shelter_id": "shelter_B", "assigned_population": 200}
            ]
        }
        
        print("\nScenario 1: Minor changes (No shelter closures)")
        events_minor = [{"type": "WEATHER_UPDATE", "desc": "Light Rain"}]
        resp1 = await engine.run_reassessment(mock_plan, events_minor)
        print(f"Result: {resp1.message}")
        
        print("\nScenario 2: Critical Change (Shelter A closes due to flooding)")
        events_critical = [{"type": "SHELTER_UPDATE", "shelter_id": "shelter_A", "status": "Closed"}]
        resp2 = await engine.run_reassessment(mock_plan, events_critical)
        print(f"Result: {resp2.message}")
        
        if resp2.data:
            print(f"New Version Created: {resp2.data['version_number']}")
            print(f"Change Reason: {resp2.data['change_reason']}")
            print(f"New Backup Assignments Generated: {len(resp2.data['new_assignments'])}")
            print(f"People dynamically displaced and reallocated: {resp2.data['new_assignments'][0]['assigned_population']}")
            
    await close_mongodb_connection()
    print("\n--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_module_10())
