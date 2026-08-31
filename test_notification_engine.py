import asyncio
from app.database.mongodb.connection import connect_to_mongodb, close_mongodb_connection, get_database
from app.api.dependencies.notifications import get_notification_repository
from app.notifications.service import NotificationService
from app.notifications.schemas import NotificationPayload
from app.notifications.constants import NotificationEvent, Channel

async def test_module_12():
    print("--- Testing Notification Engine ---")
    await connect_to_mongodb()
    db = get_database()
    
    if db is not None:
        repo = get_notification_repository(db)
        service = NotificationService(repo)
        
        payload = NotificationPayload(
            event_type=NotificationEvent.RED_ALERT,
            recipient="+919876543210, coordinator@aegis.gov.in",
            channels=[Channel.EMAIL, Channel.SMS],
            variables={"district": "Ernakulam"}
        )
        
        response = await service.send_notification(payload)
        print(f"\nDispatch Success: {response.success}")
        
        data = response.data
        print(f"Status: {data['status']}")
        print(f"Subject: {data['subject']}")
        print(f"Message: {data['message']}")
        
    await close_mongodb_connection()
    print("\n--- Test Complete ---")

if __name__ == "__main__":
    asyncio.run(test_module_12())
