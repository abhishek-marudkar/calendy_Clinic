# app/calendly/services.py
from datetime import datetime, date, time, timedelta
from typing import List
from fastapi import HTTPException
from zoneinfo import ZoneInfo

from .config import CLINIC_TZ, CLINIC_OPEN, CLINIC_CLOSE, SLOT_STEP_MINUTES, APPOINTMENT_TYPES
from .models import get_bookings_for_date, add_booking_record, NEXT_BOOKING_ID
from .schemas import BookingRequest, BookingResponse

# Local helper functions
def make_local_datetime(d: date, t: time) -> datetime:
    return datetime(d.year, d.month, d.day, t.hour, t.minute, tzinfo=CLINIC_TZ)

def overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    return not (a_end <= b_start or b_end <= a_start)

class CalendlyService:
    """Service layer for scheduling logic."""

    def get_availability(self, date_str: str, appointment_type: str):
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(status_code=400, detail="date must be YYYY-MM-DD")

        appt = appointment_type.lower()
        if appt not in APPOINTMENT_TYPES:
            raise HTTPException(status_code=400, detail=f"Unsupported appointment_type. Supported: {list(APPOINTMENT_TYPES.keys())}")

        duration = timedelta(minutes=APPOINTMENT_TYPES[appt])
        start_dt = make_local_datetime(target_date, CLINIC_OPEN)
        end_dt = make_local_datetime(target_date, CLINIC_CLOSE)

        candidates = []
        cur = start_dt
        step = timedelta(minutes=SLOT_STEP_MINUTES)
        while cur + duration <= end_dt:
            candidates.append((cur, cur + duration))
            cur += step

        existing = get_bookings_for_date(target_date.isoformat())
        available = []
        for s, e in candidates:
            collision = False
            for b in existing:
                b_s = datetime.fromisoformat(b["start"])
                b_e = datetime.fromisoformat(b["end"])
                if overlaps(s, e, b_s, b_e):
                    collision = True
                    break
            if not collision:
                available.append({
                    "start": s.isoformat(),
                    "end": e.isoformat(),
                    "start_readable": s.strftime("%Y-%m-%d %H:%M %Z"),
                    "end_readable": e.strftime("%Y-%m-%d %H:%M %Z"),
                    "appointment_type": appt
                })

        if not available:
            return {
                "date": target_date.isoformat(),
                "appointment_type": appt,
                "available": [],
                "message": "No availability for the selected date and appointment type."
            }

        return {
            "date": target_date.isoformat(),
            "appointment_type": appt,
            "available": available,
            "count": len(available)
        }

    def book_slot(self, req: BookingRequest) -> BookingResponse:
        global NEXT_BOOKING_ID
        appt = req.appointment_type.lower()
        if appt not in APPOINTMENT_TYPES:
            raise HTTPException(status_code=400, detail="Unsupported appointment_type")

        try:
            hh, mm = map(int, req.start_time.split(":"))
            st_time = time(hh, mm)
        except Exception:
            raise HTTPException(status_code=400, detail="start_time must be HH:MM")

        start_dt = make_local_datetime(req.date, st_time)
        duration = timedelta(minutes=APPOINTMENT_TYPES[appt])
        end_dt = start_dt + duration

        clinic_start = make_local_datetime(req.date, CLINIC_OPEN)
        clinic_end = make_local_datetime(req.date, CLINIC_CLOSE)
        if not (clinic_start <= start_dt and end_dt <= clinic_end):
            raise HTTPException(status_code=400, detail="Requested slot is outside clinic hours.")

        existing = get_bookings_for_date(req.date.isoformat())
        for b in existing:
            b_s = datetime.fromisoformat(b["start"])
            b_e = datetime.fromisoformat(b["end"])
            if overlaps(start_dt, end_dt, b_s, b_e):
                raise HTTPException(status_code=409, detail="Requested slot collides with an existing booking.")

        booking_id = NEXT_BOOKING_ID
        NEXT_BOOKING_ID += 1

        record = {
            "id": booking_id,
            "appointment_type": appt,
            "start": start_dt.isoformat(),
            "end": end_dt.isoformat(),
            "patient": req.patient.dict()
        }
        add_booking_record(req.date.isoformat(), record)

        return BookingResponse(
            booking_id=booking_id,
            appointment_type=appt,
            start=start_dt,
            end=end_dt,
            patient=req.patient,
            message="Booking confirmed."
        )
