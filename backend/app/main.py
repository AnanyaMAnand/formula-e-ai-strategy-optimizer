from contextlib import asynccontextmanager
import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.analytics import router as analytics_router
from app.api.auth import router as auth_router
from app.api.health import router as health_router
from app.api.predict import router as predict_router
from app.api.strategy import router as strategy_router
from app.ml.registry import registry
from app.database.session import Base, engine
from app.models import strategy_run, user  # noqa: F401


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    registry.load()
    yield


app = FastAPI(
    title="Formula E Race Intelligence API",
    version="1.0.0",
    description="Race finish predictions and historical Formula E analytics.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Formula E Race Intelligence API",
        "version": "1.0.0",
        "status": "running",
    }


app.include_router(health_router)
app.include_router(predict_router)
app.include_router(analytics_router)
app.include_router(strategy_router)
app.include_router(auth_router)
