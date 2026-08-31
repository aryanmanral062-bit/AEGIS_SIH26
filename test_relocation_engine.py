import asyncio
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.api.dependencies.relocation import get_relocation_repository, get_relocation_service
from app.api.dependencies.evaluation import get_evaluation_service, get_evaluation_repository, get_shelter_repository, get_shelter_service, get_route_service
from app.relocation.schemas import RelocationPlanRequest, PriorityGroup

async def test_module_9():
    print("--- Testing Relocation & Allocation Engine ---")
    await connect_to_mongodb()
    db = get_database()
    
    if db is not None:
        eval_repo = get_evaluation_repository(db)
        shelter_repo = get_shelter_repository(db)
        shelter_svc = get_shelter_service(shelter_repo)
        route_svc = get_route_service()
        eval_svc = get_evaluation_service(eval_repo, shelter_svc, route_svc)
        
        repo = get_relocation_repository(db)
        service = get_relocation_service(repo, eval_svc)
        
        req = RelocationPlanRequest(
            district="Ernakulam",
            state="Kerala",
            total_population=600,
            priority_groups=[
                PriorityGroup(group_name="Hospitals & Medical Needs", population=100, priority_level=1),
                PriorityGroup(group_name="Elderly & Children", population=200, priority_level=2),
                PriorityGroup(group_name="General Population", population=300, priority_level=7)
            ]
        )
        
        response = await service.generate_relocation_plan(req)
        print(f"\nSuccess: {response.success}")
        
        data = response.data
        print(f"Total to Evacuate: {data['total_population_to_evacuate']}")
        print(f"Successfully Allocated: {data['successfully_allocated']}")
        print(f"Unallocated Overflow: {data['unallocated_overflow']}")
        print(f"Confidence Score: {data['confidence_score']}%")
        
        print("\nShelter Assignments:")
        for a in data['assigned_shelters']:
            print(f" - {a['shelter_name']}: {a['assigned_population']} people")
            for alloc in a['allocations']:
                print(f"     > {alloc['priority_group']}: {alloc['allocated_count']}")
                
        print("\nCapacity Warnings:")
        for w in data['capacity_warnings']:
            print(f" ! {w}")
            
    await close_mongodb_connection()
    print("\n--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_module_9())
