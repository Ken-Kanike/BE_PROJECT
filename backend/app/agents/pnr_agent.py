from typing import Dict, Any
from app.services.railradar_client import railradar_client


class PNRPredictiveAgent:
    """
    Specialist Agent for PNR Status & Confirmation Prediction:
    - Current booking & chart status
    - Passenger coach and berth numbers
    - Predictive WL/RAC confirmation percentage
    """
    def __init__(self):
        self.agent_name = "PNRPredictiveAgent"

    async def get_pnr_status(self, pnr_number: str) -> Dict[str, Any]:
        data = await railradar_client.get_pnr_status(pnr_number)
        return {
            "card_type": "PNR_STATUS",
            "card_data": data,
            "api_endpoint": f"/pnr/{pnr_number}"
        }


pnr_agent = PNRPredictiveAgent()
