from fastapi import APIRouter, HTTPException

from app.db import GraphDatabaseUnavailable, verify_connectivity
from app.services import movie_service

router = APIRouter(prefix="/api", tags=["graph"])


@router.get("/genres")
def get_genres():
    try:
        return movie_service.all_genres()
    except GraphDatabaseUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/stats")
def get_stats():
    try:
        return movie_service.stats()
    except GraphDatabaseUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("/health")
def health():
    ok = verify_connectivity()
    return {"status": "ok" if ok else "degraded", "database": "reachable" if ok else "unreachable"}
