from fastapi import APIRouter, HTTPException, Query

from app.db import GraphDatabaseUnavailable
from app.services import movie_service
from app.models.schemas import MovieSummary, MovieDetail, SimilarMovie, ConnectionPath

router = APIRouter(prefix="/api/movies", tags=["movies"])


def _wrap(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except GraphDatabaseUnavailable as exc:
        raise HTTPException(status_code=503, detail=str(exc))


@router.get("", response_model=list[MovieSummary])
def list_movies(q: str | None = Query(default=None, description="Optional title search"),
                 limit: int = 24):
    if q:
        return _wrap(movie_service.search_movies, q, limit)
    return _wrap(movie_service.list_movies, limit)


@router.get("/{movie_id}", response_model=MovieDetail)
def get_movie(movie_id: str):
    movie = _wrap(movie_service.get_movie_detail, movie_id)
    if movie is None:
        raise HTTPException(status_code=404, detail="Movie not found")
    return movie


@router.get("/{movie_id}/similar", response_model=list[SimilarMovie])
def get_similar(movie_id: str, limit: int = 8):
    return _wrap(movie_service.similar_movies, movie_id, limit)


@router.get("/{movie_id}/neighborhood")
def get_neighborhood(movie_id: str):
    return _wrap(movie_service.movie_neighborhood, movie_id)


@router.get("/{source_id}/path/{target_id}", response_model=ConnectionPath)
def get_path(source_id: str, target_id: str):
    path = _wrap(movie_service.connection_path, source_id, target_id)
    if path is None:
        raise HTTPException(status_code=404, detail="No connection found within 8 hops")
    return path
