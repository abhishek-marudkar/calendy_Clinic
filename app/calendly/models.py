# app/calendly/models.py
from typing import Dict, List

# simple in-memory store (replace with DB for production)
BOOKINGS: Dict[str, List[dict]] = {}
NEXT_BOOKING_ID: int = 1

def get_bookings_for_date(date_key: str):
    return BOOKINGS.get(date_key, [])

def add_booking_record(date_key: str, record: dict):
    if date_key not in BOOKINGS:
        BOOKINGS[date_key] = []
    BOOKINGS[date_key].append(record)
