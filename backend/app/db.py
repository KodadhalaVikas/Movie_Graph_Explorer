"""
Database access layer.

CognoDB is a managed graph database that speaks openCypher over the Bolt
protocol, so we connect to it using the official Neo4j Python driver — no
custom SDK required. This module owns a single shared driver instance and
gives the rest of the app a small helper (`run_query`) that always uses
parameterised Cypher (never string-concatenated queries) and always fails
gracefully if the database is unreachable.
"""
from contextlib import contextmanager
from typing import Any

from neo4j import GraphDatabase
from neo4j.exceptions import ServiceUnavailable, AuthError, Neo4jError

from app.config import settings


class GraphDatabaseUnavailable(Exception):
    """Raised when CognoDB cannot be reached or rejects our credentials."""


_driver = None


def get_driver():
    global _driver
    if _driver is None:
        _driver = GraphDatabase.driver(
            settings.cognodb_uri,
            auth=(settings.cognodb_user, settings.cognodb_password),
        )
    return _driver


def verify_connectivity() -> bool:
    """Used at startup and by /health to confirm CognoDB is reachable."""
    try:
        get_driver().verify_connectivity()
        return True
    except (ServiceUnavailable, AuthError, Neo4jError, OSError, ValueError):
        # ValueError covers unresolvable hostnames (e.g. a placeholder URI
        # that was never replaced with a real CognoDB instance address).
        return False


@contextmanager
def get_session():
    try:
        driver = get_driver()
        session = driver.session()
    except (ServiceUnavailable, AuthError, OSError, ValueError) as exc:
        raise GraphDatabaseUnavailable(
            "Could not open a session with CognoDB. Check COGNODB_URI / "
            "COGNODB_PASSWORD and that the instance is running."
        ) from exc
    try:
        yield session
    finally:
        session.close()


def run_query(cypher: str, parameters: dict[str, Any] | None = None) -> list[dict]:
    """
    Execute a single parameterised Cypher statement and return a list of
    plain dicts (one per record). Every query in this project goes through
    this function so that parameter binding is enforced in one place.
    """
    parameters = parameters or {}
    try:
        with get_session() as session:
            result = session.run(cypher, parameters)
            return [record.data() for record in result]
    except GraphDatabaseUnavailable:
        raise
    except (ServiceUnavailable, AuthError, OSError, ValueError) as exc:
        raise GraphDatabaseUnavailable(
            "Lost connection to CognoDB while running a query."
        ) from exc
    except Neo4jError as exc:
        # Surface a clean message rather than leaking a raw driver traceback
        raise GraphDatabaseUnavailable(f"CognoDB rejected the query: {exc.message}") from exc


def close_driver():
    global _driver
    if _driver is not None:
        _driver.close()
        _driver = None
