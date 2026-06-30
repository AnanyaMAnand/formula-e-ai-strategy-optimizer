from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import current_user, optional_current_user
from app.database.session import get_db
from app.models.strategy_run import StrategyRun
from app.models.user import User
from app.schemas.strategy import StrategyRequest, StrategyResponse, TrackInfo
from app.services.strategy_optimizer import list_tracks, optimize_strategy

router = APIRouter(prefix="/strategy", tags=["Energy Strategy"])


@router.get("/tracks", response_model=list[TrackInfo])
def tracks():
    return list_tracks()


@router.post("/optimize", response_model=StrategyResponse)
def optimize(
    request: StrategyRequest,
    user: User | None = Depends(optional_current_user),
    db: Session = Depends(get_db),
):
    result = optimize_strategy(request)
    if user:
        db.add(
            StrategyRun(
                user_id=user.id,
                track_name=result.track.name,
                request_data=request.model_dump(mode="json"),
                result_data=result.model_dump(mode="json"),
            )
        )
        db.commit()
    return result


@router.get("/runs")
def runs(
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    records = db.scalars(
        select(StrategyRun)
        .where(StrategyRun.user_id == user.id)
        .order_by(StrategyRun.created_at.desc())
        .limit(20)
    ).all()
    return [
        {
            "id": record.id,
            "track_name": record.track_name,
            "created_at": record.created_at,
            "request": record.request_data,
            "result": record.result_data,
        }
        for record in records
    ]


@router.delete("/runs/{run_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_run(
    run_id: int,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
):
    record = db.get(StrategyRun, run_id)
    if not record or record.user_id != user.id:
        raise HTTPException(status_code=404, detail="Strategy run not found")
    db.delete(record)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
