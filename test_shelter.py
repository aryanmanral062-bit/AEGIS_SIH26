import httpx
import asyncio

async def test():
    req = {
      "name": "string",
      "district": "string",
      "state": "string",
      "latitude": 0,
      "longitude": 0,
      "capacity": 0,
      "current_occupancy": 0,
      "available_capacity": 0,
      "shelter_type": "string",
      "medical_availability": False,
      "food_availability": False,
      "water_availability": False,
      "electricity_availability": False,
      "accessibility_support": False,
      "status": "Open",
      "timestamp": "2026-08-31T10:57:25.757Z"
    }
    # Wait, the user's curl included "_id": "string",
    req["_id"] = "string"
    
    try:
        async with httpx.AsyncClient() as client:
            resp = await client.post("http://127.0.0.1:8000/api/v1/shelters", json=req, timeout=10.0)
            print("Status:", resp.status_code)
            print("Body:", resp.text)
    except Exception as e:
        print("Failed", e)

asyncio.run(test())
