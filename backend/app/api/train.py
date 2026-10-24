from fastapi import APIRouter, HTTPException
from app.services.railradar_client import railradar_client

router = APIRouter(prefix="/train", tags=["Trains & Live Telemetry"])


@router.get("/{number}/live", summary="Get live train GPS running status")
async def get_live_train_status(number: str):
    data = await railradar_client.get_live_running_status(number)
    return data


@router.get("/{number}/schedule", summary="Get train timetable halts")
async def get_train_schedule(number: str):
    # Retrieve basic timetable details
    status = await railradar_client.get_live_running_status(number)
    return {
        "train_number": number,
        "train_name": status.get("train_name"),
        "status": status.get("status", "SCHEDULED"),
        "halts": [
            {"station": "Mumbai Central (MMCT)", "arrival": "--:--", "departure": "17:00", "halt_min": 0, "day": 1},
            {"station": "Surat (ST)", "arrival": "19:42", "departure": "19:47", "halt_min": 5, "day": 1},
            {"station": "Vadodara (BRC)", "arrival": "21:05", "departure": "21:15", "halt_min": 10, "day": 1},
            {"station": "Ratlam Jn (RTM)", "arrival": "00:15", "departure": "00:18", "halt_min": 3, "day": 2},
            {"station": "Kota Jn (KOTA)", "arrival": "02:55", "departure": "03:00", "halt_min": 5, "day": 2},
            {"station": "New Delhi (NDLS)", "arrival": "08:32", "departure": "--:--", "halt_min": 0, "day": 2},
        ]
    }
