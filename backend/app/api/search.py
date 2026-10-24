from fastapi import APIRouter, Query
from app.services.railradar_client import railradar_client

router = APIRouter(prefix="/search", tags=["Train Search"])


@router.get("/trains", summary="Search scheduled trains between stations")
async def search_trains(
    source: str = Query(..., description="Source station name or code (e.g. MMCT, Mumbai)"),
    destination: str = Query(..., description="Destination station name or code (e.g. NDLS, Delhi)"),
    date: str = Query(default=None, description="Journey date YYYY-MM-DD")
):
    return await railradar_client.search_trains(source, destination, date)
