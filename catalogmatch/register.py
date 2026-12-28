"""SQLite storage for canonical operator decisions, keyed by packet and offer."""

from contextlib import closing
from enum import Enum, auto
from pathlib import Path
import sqlite3


CREATE_DECISIONS_TABLE = """CREATE TABLE IF NOT EXISTS operator_decisions (
    packet TEXT NOT NULL, query_id TEXT NOT NULL, payload TEXT NOT NULL,
    PRIMARY KEY (packet, query_id))"""


class WriteResult(Enum):
    INSERTED = auto()
    UNCHANGED = auto()


class DecisionConflict(ValueError):
    """The key already holds a different payload."""


class InvalidStoredDecision(ValueError):
    """A stored row cannot be decoded or validated for its batch."""


def _decode_text(raw: bytes) -> str:
    # SQLite's default decoding error can include the private column contents.
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidStoredDecision("Invalid text in the decision register") from None


def store_decision(database: str | Path, packet: str, query_id: str, payload: str) -> WriteResult:
    """Insert once or compare the exact text under the same write transaction."""
    with closing(sqlite3.connect(database)) as connection:
        connection.text_factory = _decode_text
        # With Python 3.12's default transaction control, INSERT starts the
        # transaction. Schema initialization can survive a failed first write.
        connection.execute(CREATE_DECISIONS_TABLE)
        with connection:
            inserted = connection.execute(
                "INSERT INTO operator_decisions VALUES (?, ?, ?) "
                "ON CONFLICT(packet, query_id) DO NOTHING",
                (packet, query_id, payload),
            )
            if inserted.rowcount:
                return WriteResult.INSERTED
            previous = connection.execute(
                "SELECT payload FROM operator_decisions WHERE packet=? AND query_id=?",
                (packet, query_id),
            ).fetchone()
            if previous is None:
                raise sqlite3.DatabaseError("Decision was not stored")
            if previous[0] != payload:
                raise DecisionConflict("A different decision already exists for this query")
            return WriteResult.UNCHANGED


def read_rows(database: str | Path, packet: str) -> list[tuple[str, str]]:
    """Read one packet in a single statement and release the reader before validation."""
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as connection:
        connection.text_factory = _decode_text
        return connection.execute(
            "SELECT query_id, payload FROM operator_decisions WHERE packet = ?", (packet,)
        ).fetchall()
