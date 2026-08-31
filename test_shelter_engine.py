import asyncio
import json
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.api.dependencies.evaluation import get_shelter_repository, get_evaluation_repository, get_shelter_service, get_route_service, get_evaluation_service
from app.models.shelter import Shelter

async def test_module_8():
    print("--- Testing Shelter & Route Engine ---")
    await connect_to_mongodb()
    db = get_database()
    
    if db is not None:
        shelter_repo = get_shelter_repository(db)
        eval_repo = get_evaluation_repository(db)
        shelter_svc = get_shelter_service(shelter_repo)
        route_svc = get_route_service()
        eval_svc = get_evaluation_service(eval_repo, shelter_svc, route_svc)
        
        # 1. Add mock shelters
        test_shelter_1 = Shelter(name="Ernakulam Govt School", district="Ernakulam", state="Kerala", latitude=9.9, longitude=76.2, capacity=500, available_capacity=500, shelter_type="School", medical_availability=True, food_availability=True)
        test_shelter_2 = Shelter(name="Kochi Community Hall", district="Ernakulam", state="Kerala", latitude=9.95, longitude=76.25, capacity=200, available_capacity=50, shelter_type="Community Hall", status="Open")
        
        await shelter_svc.add_shelter(test_shelter_1)
        await shelter_svc.add_shelter(test_shelter_2)
        
        # 2. Run Evaluation
        response = await eval_svc.evaluate_district_options(district="Ernakulam", state="Kerala")
        print(f"\nEvaluation Success: {response.success}")
        
        candidates = response.data['candidates']
        routes = response.data['route_evaluations']
        
        print(f"\nTop Candidates Found: {len(candidates)}")
        for c in candidates:
            print(f" - [Rank {c['rank']}] {c['shelter']['name']} (Score: {c['evaluation']['suitability_score']:.1f})")
            
        print(f"\nMock Routes Generated: {len(routes)}")
        for r in routes:
            print(f" - Dist: {r['estimated_distance_km']}km | Time: {r['estimated_travel_time_mins']}mins | Status: {r['route_status']}")

    await close_mongodb_connection()
    print("\n--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_module_8())
