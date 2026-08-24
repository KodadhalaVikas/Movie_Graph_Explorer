from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import close_driver
from app.routers import movies, graph

app = FastAPI(
    title="Movie Graph Explorer API",
    description="Backend for the Movie Graph Explorer, backed by CognoDB (openCypher/Bolt).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(movies.router)
app.include_router(graph.router)


@app.get("/")
def root():
    return {"service": "movie-graph-explorer-api", "docs": "/docs"}


@app.on_event("shutdown")
def shutdown_event():
    close_driver()
