# app/calendly/config.py
from datetime import time, timezone, timedelta
try:
    from zoneinfo import ZoneInfo
    # Use IANA zone if available
    CLINIC_TZ = ZoneInfo("Asia/Kolkata")
except Exception:
    # Windows fallback: fixed offset for IST (UTC+5:30)
    CLINIC_TZ = timezone(timedelta(hours=5, minutes=30))

CLINIC_OPEN = time(9, 0)
CLINIC_CLOSE = time(17, 0)
SLOT_STEP_MINUTES = 15

APPOINTMENT_TYPES = {
    "consultation": 30,
    "follow-up": 15,
    "extended": 60,
}

