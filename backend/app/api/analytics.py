from fastapi import APIRouter

from app.services.analytics import (
    get_driver_history,
    get_overview,
    get_prediction_options,
    get_team_points,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Analytics"],
)


@router.get("/driver/{driver}")
def driver(driver: str):
    return get_driver_history(driver)


@router.get("/team")
def team():
    return get_team_points()


@router.get("/overview")
def overview():
    return get_overview()


@router.get("/options")
def options():
    return get_prediction_options()
