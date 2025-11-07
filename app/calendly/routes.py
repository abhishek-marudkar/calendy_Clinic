# app/calendly/routes.py
from fastapi import APIRouter, Depends
from .services import CalendlyService
from .schemas import BookingRequest, BookingResponse

router = APIRouter()

def get_service():
    return CalendlyService()

@router.get("/availability")
def availability(date: str, appointment_type: str, service: CalendlyService = Depends(get_service)):
    """
    Query params:
      - date: YYYY-MM-DD
      - appointment_type: consultation | follow-up | extended
    """
    return service.get_availability(date, appointment_type)

@router.post("/book", response_model=BookingResponse)
def book(req: BookingRequest, service: CalendlyService = Depends(get_service)):
    return service.book_slot(req)
