from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from signalreach.routes import router
from signalreach.settings import settings

app = FastAPI(
    title="SignalReach API",
    version="0.1.0",
    description="Evidence-led prospect discovery and human-approved outreach.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)

app.include_router(router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "signalreach-api"}
