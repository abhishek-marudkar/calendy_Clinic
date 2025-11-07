# app/main.py
from fastapi import FastAPI
from app.calendly.routes import router as calendly_router
from app.faq.routes import router as faq_router

app = FastAPI(
    title="Clinic Combined API",
    version="1.0.0",
    description="Calendly scheduling + FAQ (RAG) in a single FastAPI app"
)

# include routers under prefixes
app.include_router(calendly_router, prefix="/api/calendly", tags=["Calendly"])
app.include_router(faq_router, prefix="/api/faq", tags=["FAQ"])

@app.get("/", summary="Root")
def root():
    return {"message": "Clinic API (Calendly + FAQ). See /docs"}
