from typing import Dict, Any
from app.services.deeplink_builder import build_irctc_booking_deeplink


class IRCTCBookingAgent:
    """
    Specialist Agent for IRCTC Booking Transactions:
    - Synthesizes 1-click verified IRCTC pre-filled deep-links
    - Compliant with Indian Railways official ticketing policies
    """
    def __init__(self):
        self.agent_name = "IRCTCBookingAgent"

    async def generate_booking_card(
        self,
        train_number: str,
        source: str = "MMCT",
        destination: str = "NDLS",
        journey_date: str = "2026-11-10",
        travel_class: str = "3A",
        quota: str = "GN"
    ) -> Dict[str, Any]:
        deeplink = build_irctc_booking_deeplink(
            train_number=train_number,
            source_code=source,
            destination_code=destination,
            journey_date=journey_date,
            travel_class=travel_class,
            quota=quota
        )
        card_data = {
            "train_number": train_number,
            "train_name": "Tejas Rajdhani Express" if train_number == "12951" else f"Express {train_number}",
            "source_code": source,
            "destination_code": destination,
            "journey_date": journey_date,
            "travel_class": travel_class,
            "quota": quota,
            "booking_url": deeplink
        }
        return {
            "card_type": "IRCTC_BOOKING",
            "card_data": card_data,
            "api_endpoint": "https://www.irctc.co.in/nget/booking"
        }


booking_agent = IRCTCBookingAgent()
