from fastapi import APIRouter
from pydantic import BaseModel
from app.agents.booking_agent import booking_agent

router = APIRouter(prefix="/booking", tags=["IRCTC Deep-Link Booking"])


class BookingRequest(BaseModel):
    train_number: str
    source: str = "MMCT"
    destination: str = "NDLS"
    journey_date: str = "2026-11-10"
    travel_class: str = "3A"
    quota: str = "GN"


@router.post("/deeplink", summary="Generate official 1-click IRCTC booking URL")
async def generate_booking_url(payload: BookingRequest):
    return await booking_agent.generate_booking_card(
        train_number=payload.train_number,
        source=payload.source,
        destination=payload.destination,
        journey_date=payload.journey_date,
        travel_class=payload.travel_class,
        quota=payload.quota
    )
