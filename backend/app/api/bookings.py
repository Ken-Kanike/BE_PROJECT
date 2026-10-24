"""
Bookings Management & E-Ticket Retrieval Router
===============================================
Provides REST endpoints to list user bookings, query booking details by PNR,
and render/download printable Official IRCTC Electronic Reservation Slips.
"""

from typing import List, Optional
from fastapi import APIRouter, HTTPException, status
from fastapi.responses import HTMLResponse

from db.database import db_manager
from app.config import settings
from app.services.ticket_generator import generate_ers_ticket_html

router = APIRouter(prefix="/bookings", tags=["Bookings & E-Tickets"])


@router.get("", summary="List all user bookings")
async def list_user_bookings(limit: int = 50):
    """Returns list of all booked tickets with passenger allocations."""
    bookings = db_manager.list_bookings(limit=limit)
    return {
        "count": len(bookings),
        "bookings": bookings
    }


@router.get("/{pnr}", summary="Get booking details by 10-digit PNR")
async def get_booking_details(pnr: str):
    """Retrieves full booking record by PNR number."""
    booking = db_manager.get_booking_by_pnr(pnr)
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No booking record found for PNR {pnr}."
        )
    return booking


@router.get("/{pnr}/ticket", summary="Render Printable IRCTC Electronic Reservation Slip")
async def render_ticket_html(pnr: str):
    """Returns the official printable IRCTC HTML ticket for browser viewing and printing."""
    ticket_file = settings.TICKETS_DIR / f"ERS_{pnr}.html"
    if ticket_file.exists():
        with open(ticket_file, "r", encoding="utf-8") as f:
            content = f.read()
        return HTMLResponse(content=content)

    # If not on disk, generate dynamically from database record
    booking = db_manager.get_booking_by_pnr(pnr)
    if not booking:
        # Generate demo sample ticket for preview
        booking = {
            "pnr_number": pnr,
            "train_number": "12951",
            "train_name": "Tejas Rajdhani Express",
            "source_station": "MMCT",
            "destination_station": "NDLS",
            "journey_date": "2026-10-26",
            "travel_class": "3A",
            "quota": "GN",
            "total_fare": 1820.0,
            "passengers": [
                {"name": "Passenger 1", "age": 30, "gender": "M", "status": "CNF", "coach": "B3", "berth": "42", "berth_type": "Lower Berth"}
            ]
        }
    html_content = generate_ers_ticket_html(booking)
    return HTMLResponse(content=html_content)
