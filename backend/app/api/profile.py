"""
Profile & Passenger Settings API
=================================
Allows retrieval and updating of user account details, preferences,
contact info, and concession categories.
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from app.services.db_service import db_manager

router = APIRouter(prefix="/profile", tags=["Profile"])


class ProfileUpdateRequest(BaseModel):
    user_id: Optional[str] = "default_user"
    full_name: Optional[str] = None
    name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    mobile: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    berth_preference: Optional[str] = None
    berth: Optional[str] = None
    food_preference: Optional[str] = None
    concession_category: Optional[str] = None
    aadhaar_number: Optional[str] = None


@router.get("")
async def get_profile(user_id: str = Query("default_user")):
    """Retrieves stored profile and passenger preferences."""
    profile = db_manager.get_user_profile(user_id)
    return {
        "status": "SUCCESS",
        "profile": profile
    }


@router.post("")
async def update_profile(body: ProfileUpdateRequest):
    """Updates stored profile and passenger preferences."""
    user_id = body.user_id or "default_user"
    data = body.model_dump(exclude_unset=True)
    updated = db_manager.update_user_profile(user_id, data)
    return {
        "status": "SUCCESS",
        "message": "User profile successfully updated.",
        "profile": updated
    }
