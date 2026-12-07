"""
VoyageCraft — Travel Agent & Trip Planner Application (FastAPI Entrypoint).
Serves both REST API routes (/api/*) and the modular web frontend (/).
"""

import hashlib
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from backend.database import init_db, get_connection
from backend.schemas import DemoLoginRequest
from backend.routes import packages, itineraries, bookings

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="VoyageCraft — Travel Agent & Trip Planner API",
    description="Educational full-stack Travel Agent & Trip Planner with curated packages, day-wise itinerary builder, dynamic cost estimator, booking requests, and agent management dashboard.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register modular API routers
app.include_router(packages.router)
app.include_router(itineraries.router)
app.include_router(bookings.router)


@app.get("/api/health", tags=["System"])
def health_check():
    return {"status": "ok", "service": "VoyageCraft Travel Planner"}


@app.post("/api/auth/demo-login", tags=["Auth"])
def demo_login(payload: DemoLoginRequest):
    pw_hash = hashlib.sha256(payload.password.encode("utf-8")).hexdigest()
    with get_connection() as conn:
        user = conn.execute(
            "SELECT id, name, email, role FROM users WHERE LOWER(email) = LOWER(?) AND password_hash = ?",
            (payload.email.strip(), pw_hash),
        ).fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid demo credentials.")
    return {"user": dict(user), "message": f"Signed in as {user['role'].title()}"}


# Serve modular frontend static assets
app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")


@app.get("/", include_in_schema=False)
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")
