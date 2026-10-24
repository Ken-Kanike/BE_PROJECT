from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class LiveStatusCard(BaseModel):
    train_number: str
    train_name: str
    current_station: str
    next_station: Optional[str] = None
    delay_minutes: int = 0
    delay_text: str = "On Time"
    distance_covered_km: Optional[int] = None
    eta_next_station: Optional[str] = None
    last_updated: str
    is_live_gps: bool = True


class TrainSearchResultItem(BaseModel):
    train_number: str
    train_name: str
    departure_time: str
    arrival_time: str
    duration: str
    from_station: str
    to_station: str
    classes: List[str] = Field(default_factory=lambda: ["3A", "2A", "1A", "SL"])


class TrainSearchCard(BaseModel):
    source_station: str
    destination_station: str
    journey_date: str
    trains: List[TrainSearchResultItem]


class PassengerPNRStatus(BaseModel):
    passenger_number: int
    booking_status: str
    current_status: str
    coach: Optional[str] = None
    berth: Optional[str] = None
    berth_type: Optional[str] = None


class PNRStatusCard(BaseModel):
    pnr_number: str
    train_number: str
    train_name: str
    journey_date: str
    source_station: str
    destination_station: str
    travel_class: str
    chart_status: str
    confirmation_probability: Optional[str] = None
    passengers: List[PassengerPNRStatus]


class PolicyCard(BaseModel):
    query: str
    policy_category: str
    title: str
    official_rule_summary: str
    full_clause: str
    document_source: str
    similarity_score: float


class IRCTCBookingCard(BaseModel):
    train_number: str
    train_name: str
    source_code: str
    destination_code: str
    journey_date: str
    travel_class: str
    quota: str
    booking_url: str
