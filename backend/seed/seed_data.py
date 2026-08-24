"""
Seed script: loads seed/data.json into CognoDB.

Run from the backend/ directory with:
    python -m seed.seed_data

Reads COGNODB_URI / COGNODB_USER / COGNODB_PASSWORD from the environment
(via app.config, which loads backend/.env). Uses MERGE everywhere so it's
safe to re-run.
"""
import json
import pathlib
import sys

# Allow running as `python -m seed.seed_data` from backend/
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from app.config import settings  # noqa: E402
from neo4j import GraphDatabase  # noqa: E402


DATA_PATH = pathlib.Path(__file__).resolve().parent / "data.json"


def load_data() -> dict:
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def seed(tx, data: dict):
    # Constraints first for fast lookups + uniqueness
    tx.run("CREATE CONSTRAINT movie_id IF NOT EXISTS FOR (m:Movie) REQUIRE m.id IS UNIQUE")
    tx.run("CREATE CONSTRAINT person_id IF NOT EXISTS FOR (p:Person) REQUIRE p.id IS UNIQUE")
    tx.run("CREATE CONSTRAINT genre_name IF NOT EXISTS FOR (g:Genre) REQUIRE g.name IS UNIQUE")

    for m in data["movies"]:
        tx.run(
            """
            MERGE (movie:Movie {id: $id})
            SET movie.title = $title, movie.year = $year, movie.rating = $rating,
                movie.plot = $plot, movie.color = $color
            """,
            **{k: v for k, v in m.items() if k != "genres"},
        )
        for genre in m["genres"]:
            tx.run(
                """
                MERGE (g:Genre {name: $genre})
                WITH g
                MATCH (movie:Movie {id: $id})
                MERGE (movie)-[:HAS_GENRE]->(g)
                """,
                genre=genre, id=m["id"],
            )

    for p in data["people"]:
        tx.run("MERGE (person:Person {id: $id}) SET person.name = $name", **p)

    for rel in data["acted_in"]:
        tx.run(
            """
            MATCH (p:Person {id: $person}), (m:Movie {id: $movie})
            MERGE (p)-[r:ACTED_IN]->(m)
            SET r.character = $character
            """,
            **rel,
        )

    for rel in data["directed"]:
        tx.run(
            """
            MATCH (p:Person {id: $person}), (m:Movie {id: $movie})
            MERGE (p)-[:DIRECTED]->(m)
            """,
            **rel,
        )


def main():
    data = load_data()
    print(f"Connecting to {settings.cognodb_uri} ...")
    driver = GraphDatabase.driver(
        settings.cognodb_uri, auth=(settings.cognodb_user, settings.cognodb_password)
    )
    try:
        driver.verify_connectivity()
        with driver.session() as session:
            session.execute_write(seed, data)
        print(
            f"Seeded {len(data['movies'])} movies, {len(data['people'])} people, "
            f"{len(data['acted_in'])} ACTED_IN and {len(data['directed'])} DIRECTED relationships."
        )
    finally:
        driver.close()


if __name__ == "__main__":
    main()
