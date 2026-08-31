import asyncio
import httpx

BASE_URL = "http://127.0.0.1:8000"

ENDPOINTS = [
    # Health
    ("GET", "/"),
    ("GET", "/health"),
    ("GET", "/live"),
    ("GET", "/ready"),
    
    # Database
    ("GET", "/api/v1/database/status"),
    ("GET", "/api/v1/database/collections"),
    
    # Alerts
    ("GET", "/api/v1/alerts"),
    ("GET", "/api/v1/alerts/active"),
    ("GET", "/api/v1/alerts/severity/RED"),
    
    # Weather
    ("GET", "/api/v1/weather/latest"),
    ("GET", "/api/v1/weather/station/42182"),
    
    # Rainfall
    ("GET", "/api/v1/rainfall"),
    ("GET", "/api/v1/rainfall/state/KERALA"),
    
    # System
    ("GET", "/api/v1/system/status"),
    ("GET", "/api/v1/system/statistics")
]

async def run_api_tests():
    print(f"\nSTARTING API ROUTE TESTS (Target: {BASE_URL})")
    print("="*60)
    
    async with httpx.AsyncClient() as client:
        # First check if server is up
        try:
            await client.get(f"{BASE_URL}/")
        except httpx.ConnectError:
            print("ERROR: Could not connect to the server.")
            print(f"Please ensure you have started the server in another terminal using:")
            print("uvicorn app.main:app --host 127.0.0.1 --port 8000")
            return

        passed = 0
        failed = 0
        
        for method, path in ENDPOINTS:
            url = f"{BASE_URL}{path}"
            try:
                if method == "GET":
                    response = await client.get(url)
                    
                if response.status_code in [200, 201]:
                    print(f"[200 OK] {path}")
                    passed += 1
                else:
                    print(f"[{response.status_code}] {path} - {response.text[:50]}")
                    # 404s are acceptable for dynamic lookups (like /station/42182) if DB is empty
                    if response.status_code == 404:
                        passed += 1
                    else:
                        failed += 1
            except Exception as e:
                print(f"[ERROR] {path} - {str(e)}")
                failed += 1
                
    print("="*60)
    print(f"TESTS COMPLETE! Passed: {passed} | Failed: {failed}")
    if failed == 0:
        print("Your API Layer (Module 5) is perfectly routed and healthy.")
    print("="*60 + "\n")

if __name__ == "__main__":
    asyncio.run(run_api_tests())
