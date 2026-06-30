from fastapi import APIRouter

from app.ml.registry import registry

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    return {
        "status": "healthy" if registry.is_loaded else "starting",
        "model_loaded": registry.is_loaded,
    }
