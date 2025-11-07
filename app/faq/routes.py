# app/faq/routes.py
from fastapi import APIRouter, HTTPException
from .schemas import AskRequest, AskResponse
from .rag_service import FAQRAGService
import os

router = APIRouter()

# initialize service with the sample clinic_info.json included
faq_file = "app/faq/clinic_info.json"
faq_service = FAQRAGService(faq_path=faq_file, openai_api_key=os.getenv("OPENAI_API_KEY", None))

@router.post("/ask-faq", response_model=AskResponse)
def ask_faq(req: AskRequest):
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    # simple follow-up handling: if follow_up True, we just prepend last Q? for this simple demo we ignore complex state
    answer = faq_service.generate_answer(req.question)
    return AskResponse(answer=answer)
