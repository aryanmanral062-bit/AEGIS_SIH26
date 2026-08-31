import traceback
from fastapi.testclient import TestClient
from app.main import app

with TestClient(app) as client:
    req = {
      "_id": "string",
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
    try:
        response = client.post("/api/v1/shelters", json=req)
        print("Status:", response.status_code)
        print("Body:", response.text)
    except Exception as e:
        traceback.print_exc()
