from fastapi import APIRouter
from app.services.railradar_client import railradar_client

router = APIRouter(prefix="/pnr", tags=["PNR Enquiries"])


@router.get("/{pnr}", summary="Check 10-digit PNR status and confirmation probabilities")
async def get_pnr_status(pnr: str):
    return await railradar_client.get_pnr_status(pnr)
