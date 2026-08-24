from pydantic import BaseModel


class MovieSummary(BaseModel):
    id: str
    title: str
    year: int
    rating: float | None = None
    color: str | None = None
    genres: list[str] = []


class CastMember(BaseModel):
    id: str | None = None
    name: str | None = None
    character: str | None = None


class MovieDetail(BaseModel):
    id: str
    title: str
    year: int
    rating: float | None = None
    plot: str | None = None
    color: str | None = None
    cast: list[CastMember] = []
    directors: list[str] = []
    genres: list[str] = []


class SimilarMovie(BaseModel):
    id: str
    title: str
    year: int
    color: str | None = None
    sharedActors: list[str]
    sharedGenreCount: int


class PathNode(BaseModel):
    id: str
    label: str
    kind: str


class ConnectionPath(BaseModel):
    nodes: list[PathNode]
    hops: int


class HealthStatus(BaseModel):
    status: str
    database: str
