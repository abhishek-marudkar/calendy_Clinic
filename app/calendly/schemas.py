# app/calendly/schemas.py
from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import date, datetime

class PatientInfo(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None

class BookingRequest(BaseModel):
    date: date
    start_time: str = Field(..., description="HH:MM (24h)")
    appointment_type: str
    patient: PatientInfo

class BookingResponse(BaseModel):
    booking_id: int
    appointment_type: str
    start: datetime
    end: datetime
    patient: PatientInfo
    message: str
