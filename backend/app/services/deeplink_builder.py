from urllib.parse import urlencode


def build_irctc_booking_deeplink(
    train_number: str,
    source_code: str,
    destination_code: str,
    journey_date: str,
    travel_class: str = "3A",
    quota: str = "GN"
) -> str:
    """
    Builds official pre-filled IRCTC deep-link URL.
    IRCTC e-ticketing official portal URL format:
    https://www.irctc.co.in/nget/train-search?trainNo=...&src=...&dest=...
    """
    base_url = "https://www.irctc.co.in/nget/booking"
    params = {
        "trainNo": str(train_number).strip(),
        "source": str(source_code).upper().strip(),
        "destination": str(destination_code).upper().strip(),
        "journeyDate": str(journey_date).strip(),
        "journeyClass": str(travel_class).upper().strip(),
        "quota": str(quota).upper().strip()
    }
    return f"{base_url}?{urlencode(params)}"
