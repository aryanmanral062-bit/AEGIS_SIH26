import asyncio
import logging
from datetime import datetime, timezone
import uuid

from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection
import app.database.mongodb.connection as db_conn
from app.database.repositories.alert_repository import AlertRepository
from app.services.alert_service import AlertService
from app.models.alert import AlertModel

# Silence verbose loggers for a cleaner test output
logging.getLogger("motor").setLevel(logging.WARNING)
logging.getLogger("pymongo").setLevel(logging.WARNING)
logging.basicConfig(level=logging.INFO, format="%(message)s")

async def run_tests():
    print("\n" + "="*50)
    print("STARTING MODULE 3 & 4 INTEGRATION TEST")
    print("="*50 + "\n")
    
    # 1. Connect to Database (Module 3)
    print("[1/4] Connecting to MongoDB...")
    await connect_to_mongodb()
    
    # Check if MongoDB is actually running (handling degraded mode)
    if db_conn._database is None:
        print("\n[ERROR] MongoDB connection failed!")
        print("Please ensure MongoDB is running locally on port 27017, or set")
        print("AEGIS_MONGODB_URI in your .env file to a valid Atlas connection string.")
        return
        
    print("Database Connected successfully.\n")
    
    # 2. Initialize Repository and Service (Module 3 & 4)
    print("[2/4] Initializing Repository and Service Layers...")
    alert_repo = AlertRepository(db_conn._database)
    alert_service = AlertService(alert_repo)
    print("Dependency Injection successful.\n")
    
    # 3. Create a Test Model (Module 3)
    print("[3/4] Testing Alert Creation (Service -> Repository -> MongoDB)...")
    test_alert = AlertModel(
        alert_id=str(uuid.uuid4()),
        title="Heavy Rainfall Warning",
        description="Test flood warning from CLI script.",
        disaster_type="Flood",
        severity="RED",
        state="KERALA",
        district="Ernakulam",
        source="IMD_MOCK",
        active=True,
        issued_at=datetime.now(tz=timezone.utc)
    )
    
    # 4. Use Service to save it (Module 4)
    response = await alert_service.create_alert(test_alert)
    
    if response.success:
        print(f"Success! Alert saved to Database. MongoDB Document ID: {response.data['id']}\n")
    else:
        print(f"Service responded: {response.message}\n")
        
    # 5. Use Service to retrieve active alerts
    print("[4/4] Testing Alert Retrieval (MongoDB -> Repository -> Service)...")
    fetch_response = await alert_service.get_active_alerts()
    
    if fetch_response.success:
        print(f"Retrieved {len(fetch_response.data)} active alerts.")
        if fetch_response.data:
            latest = fetch_response.data[0]
            print(f"   => Latest Alert Found: [{latest.get('severity')}] {latest.get('title')} in {latest.get('district')}, {latest.get('state')}")
        else:
            print("   => No alerts returned in data array.")
    else:
        print(f"Failed to retrieve: {fetch_response.message}")

    # Cleanup
    print("\n[Cleanup] Closing MongoDB connections...")
    await close_mongodb_connection()
    
    print("\n" + "="*50)
    print("MODULE 3 & 4 TESTS COMPLETE")
    print("="*50 + "\n")

if __name__ == "__main__":
    asyncio.run(run_tests())
