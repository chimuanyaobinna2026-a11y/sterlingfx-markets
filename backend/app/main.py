from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .database import Base, engine
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1] / ".env")
from .routes import router

Base.metadata.create_all(bind=engine)
app = FastAPI(
    title="SterlingFx Markets API",
    version="1.0.0",
    description="Demo-only trading prototype API. No live trading or real-money functions."
)
app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "http://127.0.0.1:8000",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/api/health")
def health():
    return {"status":"ok","environment":"DEMO_ONLY","live_trading":False}

frontend = Path(__file__).resolve().parents[2] / "frontend"
app.mount("/", StaticFiles(directory=str(frontend), html=True), name="frontend")
