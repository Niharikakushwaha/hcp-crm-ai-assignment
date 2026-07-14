from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.models import db_models  # noqa: F401 ensures models are registered
from app.routers import interactions, hcps, chat
from app.config import settings

Base.metadata.create_all(bind=engine)

app = FastAPI(title="AI-First HCP CRM API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(interactions.router)
app.include_router(hcps.router)
app.include_router(chat.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
