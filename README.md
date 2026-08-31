# AEGIS Backend - SIH MVP

AI-powered Geospatial Disaster Intelligence System.

## Project Architecture
This project implements a Clean Architecture in FastAPI:
- `app/api/`: REST endpoints, dependencies, and routers
- `app/services/`: Core business logic and use cases
- `app/database/`: MongoDB motor repositories
- `app/models/` & `app/schemas/`: Pydantic definitions
- Feature Modules: `app/ai/`, `app/relocation/`, `app/reassessment/`, `app/auth/`, `app/notifications/`

## Current Status (MVP)
The backend is fully built to support the Smart India Hackathon requirements. 
- **Mock Implementations**: IMD weather data, government APIs, Email/SMS dispatches are currently safely mocked to prevent accidental live triggers.
- **Future Integrations Supported**: The architecture allows swapping `MockProvider` classes with real `TwilioProvider` or `GovAPIConnector` classes without touching the core business logic.

## Developer Setup
1. `python -m venv .venv`
2. Activate virtual environment.
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in local MongoDB details.
5. `uvicorn app.main:app --reload`

## Production Deployment
This repository is prepared for deployment on Render, Railway, or standard Docker hosts. Ensure you define `MONGODB_URI` and `JWT_SECRET` in your hosting provider's environment variable settings.

## Known Limitations
- Background task queues (e.g. Celery) are not implemented; notification fan-outs happen synchronously.
- Population assignment is currently deterministic but not geographically routed via a real mapping engine (uses mock distance generator).
