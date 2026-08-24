"""
All Cypher queries for the Movie Graph Explorer live here, each one
parameterised (never string-concatenated) and each one documented with
what it does and why it needs a graph database.
"""
from app.db import run_query


def search_movies(query: str, limit: int = 20) -> list[dict]:
    """Simple 0-hop lookup: title search, case-insensitive."""
    cypher = """
    MATCH (m:Movie)
    WHERE toLower(m.title) CONTAINS toLower($q)
    OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
    WITH m, collect(DISTINCT g.name) AS genres
    RETURN m.id AS id, m.title AS title, m.year AS year,
           m.rating AS rating, m.color AS color, genres
    ORDER BY m.year DESC
    LIMIT $limit
    """
    return run_query(cypher, {"q": query, "limit": limit})


def list_movies(limit: int = 24) -> list[dict]:
    cypher = """
    MATCH (m:Movie)
    OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
    WITH m, collect(DISTINCT g.name) AS genres
    RETURN m.id AS id, m.title AS title, m.year AS year,
           m.rating AS rating, m.color AS color, genres
    ORDER BY m.year DESC
    LIMIT $limit
    """
    return run_query(cypher, {"limit": limit})


def get_movie_detail(movie_id: str) -> dict | None:
    """
    1-hop traversal: a movie together with its cast, director and genres.
    In a relational schema this is at least three joins (movies, cast,
    people, genres); here it is one pattern match.
    """
    cypher = """
    MATCH (m:Movie {id: $id})
    OPTIONAL MATCH (actor:Person)-[r:ACTED_IN]->(m)
    OPTIONAL MATCH (director:Person)-[:DIRECTED]->(m)
    OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
    RETURN m.id AS id, m.title AS title, m.year AS year, m.rating AS rating,
           m.plot AS plot, m.color AS color,
           collect(DISTINCT {id: actor.id, name: actor.name, character: r.character}) AS cast,
           collect(DISTINCT director.name) AS directors,
           collect(DISTINCT g.name) AS genres
    """
    rows = run_query(cypher, {"id": movie_id})
    if not rows:
        return None
    row = rows[0]
    row["cast"] = [c for c in row["cast"] if c.get("id") is not None]
    row["directors"] = [d for d in row["directors"] if d is not None]
    row["genres"] = [g for g in row["genres"] if g is not None]
    return row


def similar_movies(movie_id: str, limit: int = 8) -> list[dict]:
    """
    THE headline multi-hop query (2 hops): Movie -> Person -> Movie.
    Finds other movies that share at least one actor with this movie,
    then also counts shared genres for ranking.

    This is the query a relational database finds awkward: you'd need a
    self-join through a bridge (cast) table twice, deduplicate the shared
    actor names, and separately join through a genre bridge table — all in
    one query, with no natural way to express "traverse outward through
    people" without hardcoding the join depth. Here it's a single pattern.
    """
    cypher = """
    MATCH (m1:Movie {id: $id})<-[:ACTED_IN]-(p:Person)-[:ACTED_IN]->(m2:Movie)
    WHERE m1 <> m2
    WITH m1, m2, collect(DISTINCT p.name) AS sharedActors
    OPTIONAL MATCH (m1)-[:HAS_GENRE]->(g:Genre)<-[:HAS_GENRE]-(m2)
    WITH m2, sharedActors, count(DISTINCT g) AS sharedGenreCount
    RETURN m2.id AS id, m2.title AS title, m2.year AS year, m2.color AS color,
           sharedActors, sharedGenreCount
    ORDER BY sharedGenreCount DESC, size(sharedActors) DESC
    LIMIT $limit
    """
    return run_query(cypher, {"id": movie_id, "limit": limit})


def connection_path(source_id: str, target_id: str) -> dict | None:
    """
    Variable-length shortest path between two movies through any mix of
    ACTED_IN / DIRECTED relationships (a 'six degrees of separation'
    style query). Relational SQL cannot express an unbounded-length,
    unknown-shape path like this without an explicit recursive CTE per
    relationship type and a hardcoded max depth; Cypher expresses it in
    one line via shortestPath().
    """
    cypher = """
    MATCH (a:Movie {id: $source}), (b:Movie {id: $target})
    MATCH path = shortestPath((a)-[:ACTED_IN|DIRECTED*..8]-(b))
    RETURN [n IN nodes(path) | {
             id: coalesce(n.id, ''), label: coalesce(n.title, n.name),
             kind: CASE WHEN n:Movie THEN 'Movie' ELSE 'Person' END
           }] AS nodes,
           length(path) AS hops
    """
    rows = run_query(cypher, {"source": source_id, "target": target_id})
    return rows[0] if rows else None


def movie_neighborhood(movie_id: str) -> dict:
    """
    Returns the 1-hop neighborhood (cast, director, genres) shaped as
    generic nodes/edges for the frontend's graph visualisation.
    """
    cypher = """
    MATCH (m:Movie {id: $id})
    OPTIONAL MATCH (actor:Person)-[:ACTED_IN]->(m)
    OPTIONAL MATCH (director:Person)-[:DIRECTED]->(m)
    OPTIONAL MATCH (m)-[:HAS_GENRE]->(g:Genre)
    WITH m,
         collect(DISTINCT {id: actor.id, name: actor.name, type: 'Person'}) AS actors,
         collect(DISTINCT {id: director.id, name: director.name, type: 'Person'}) AS directors,
         collect(DISTINCT {id: g.name, name: g.name, type: 'Genre'}) AS genres
    RETURN m.id AS movieId, m.title AS movieTitle,
           [a IN actors WHERE a.id IS NOT NULL] AS actors,
           [d IN directors WHERE d.id IS NOT NULL] AS directors,
           [g IN genres WHERE g.id IS NOT NULL] AS genres
    """
    rows = run_query(cypher, {"id": movie_id})
    return rows[0] if rows else {"movieId": movie_id, "actors": [], "directors": [], "genres": []}


def all_genres() -> list[dict]:
    cypher = "MATCH (g:Genre) RETURN g.name AS name ORDER BY g.name"
    return run_query(cypher)


def stats() -> dict:
    cypher = """
    MATCH (m:Movie) WITH count(m) AS movies
    MATCH (p:Person) WITH movies, count(p) AS people
    MATCH ()-[r]->() RETURN movies, people, count(r) AS relationships
    """
    rows = run_query(cypher)
    return rows[0] if rows else {"movies": 0, "people": 0, "relationships": 0}
