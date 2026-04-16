from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from db.database import get_db
from db.models import Settings

router = APIRouter(prefix="/settings", tags=["Settings"])

class SettingsUpdate(BaseModel):
    ai_api_url: str = ""
    ai_model: str = "gpt-3.5-turbo"
    ai_api_key: str = ""
    google_client_id: str = ""
    google_client_secret: str = ""

@router.get("/")
def get_settings(db: Session = Depends(get_db)):
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)
        db.commit()
        db.refresh(settings)

    return {
        "ai_api_url": settings.ai_api_url,
        "ai_model": settings.ai_model,
        "google_client_id": settings.google_client_id,
        "has_ai_api_key": bool(settings.ai_api_key_encrypted),
        "has_google_secret": bool(settings.google_client_secret_encrypted)
    }

@router.put("/")
def update_settings(data: SettingsUpdate, db: Session = Depends(get_db)):
    settings = db.query(Settings).first()
    if not settings:
        settings = Settings()
        db.add(settings)

    if data.ai_api_url:
        settings.ai_api_url = data.ai_api_url
    if data.ai_model:
        settings.ai_model = data.ai_model
    if data.ai_api_key:
        settings.ai_api_key = data.ai_api_key
    if data.google_client_id:
        settings.google_client_id = data.google_client_id
    if data.google_client_secret:
        settings.google_client_secret = data.google_client_secret

    db.commit()
    return {"status": "success"}