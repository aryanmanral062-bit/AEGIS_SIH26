from fastapi import Depends
from app.database.repositories.alert_repository import AlertRepository
from app.api.dependencies.repositories import get_alert_repository
from app.services.alert_service import AlertService

def get_alert_service(
    repo: AlertRepository = Depends(get_alert_repository)
) -> AlertService:
    return AlertService(repo)
