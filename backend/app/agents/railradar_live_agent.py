from typing import Dict, Any
from app.services.railradar_client import railradar_client


class RailRadarLiveAgent:
    """
    Specialist Agent for Live Railway Operations:
    - Real-time GPS running tracking
    - Current delay calculation & next station arrival
    - Multi-train route search
    """
    def __init__(self):
        self.agent_name = "RailRadarLiveAgent"

    async def get_running_status(self, train_number: str) -> Dict[str, Any]:
        data = await railradar_client.get_live_running_status(train_number)
        return {
            "card_type": "LIVE_TRAIN_STATUS",
            "card_data": data,
            "api_endpoint": f"/trains/{train_number}/live"
        }

    async def search_trains(self, source: str, destination: str, journey_date: str = None) -> Dict[str, Any]:
        data = await railradar_client.search_trains(source, destination, journey_date)
        return {
            "card_type": "TRAIN_SEARCH_RESULTS",
            "card_data": data,
            "api_endpoint": f"/trains/between"
        }


railradar_live_agent = RailRadarLiveAgent()
