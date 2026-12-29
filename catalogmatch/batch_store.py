"""Persist immutable monitor CSV pairs in an explicitly initialized local store."""

from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Any

from .batch import assemble_packet
from .csv_input import read_table
from .register import CREATE_DECISIONS_TABLE, WriteResult, insert_or_compare
from .workflow import prepare_decision


PROCESSING_VERSION = "monitor-review-1"
MAX_CSV_BYTES = 64 * 1024
MAX_OFFERS = 100
MAX_REFERENCES = 200
_APPLICATION_ID = 0x434D4253  # CMBS, distinct from a standalone decision register.


class BatchLimitExceeded(ValueError):
    """An input exceeds the local store's byte or row budget."""


class BatchNotFound(LookupError):
    """The store is valid but has no such packet."""


class InvalidBatchStore(sqlite3.DatabaseError):
    """The file is missing the store identifier or required schema."""


class InvalidStoredBatch(ValueError):
    """The stored inputs cannot reproduce the requested packet."""


class IncompatibleBatch(ValueError):
    """This processing version cannot interpret the stored batch."""


def _connect(database: str | Path, *, write: bool) -> sqlite3.Connection:
    uri = Path(database).resolve().as_uri() + ("?mode=rw" if write else "?mode=ro")
    return sqlite3.connect(uri, uri=True)


def initialize_store(database: str | Path) -> None:
    """Reserve a new file exclusively and commit both tables together."""
    Path(database).touch(mode=0o600, exist_ok=False)
    with closing(_connect(database, write=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        db.execute(f"PRAGMA application_id = {_APPLICATION_ID}")
        db.execute("""CREATE TABLE batches (
            packet TEXT PRIMARY KEY NOT NULL, processing_version TEXT NOT NULL,
            offers_csv BLOB NOT NULL, catalog_csv BLOB NOT NULL)""")
        db.execute(CREATE_DECISIONS_TABLE)


def _check_store(db: sqlite3.Connection) -> None:
    if db.execute("PRAGMA application_id").fetchone() != (_APPLICATION_ID,):
        raise InvalidBatchStore("Expected a CatalogMatch batch store")

    def columns(table: str) -> list[tuple[str, str, int, int]]:
        return db.execute(
            'SELECT name, type, "notnull", pk FROM pragma_table_info(?) ORDER BY cid', (table,)
        ).fetchall()

    if columns("batches") != [
        ("packet", "TEXT", 1, 1), ("processing_version", "TEXT", 1, 0),
        ("offers_csv", "BLOB", 1, 0), ("catalog_csv", "BLOB", 1, 0),
    ] or columns("operator_decisions") != [
        ("packet", "TEXT", 1, 1), ("query_id", "TEXT", 1, 2), ("payload", "TEXT", 1, 0),
    ]:
        raise InvalidBatchStore("Invalid batch store schema")


def _prepare(offers_bytes: bytes, catalog_bytes: bytes) -> dict[str, Any]:
    # Apply the same limits on recovery, before scanning the catalog per offer.
    if len(offers_bytes) > MAX_CSV_BYTES or len(catalog_bytes) > MAX_CSV_BYTES:
        raise BatchLimitExceeded("CSV byte limit exceeded")
    offers = read_table(offers_bytes, "offers", "offer_id")
    catalog = read_table(catalog_bytes, "catalog", "catalog_id")
    if len(offers[0]) > MAX_OFFERS or len(catalog[0]) > MAX_REFERENCES:
        raise BatchLimitExceeded("CSV row limit exceeded")
    return assemble_packet(offers, catalog)


def _read_pair(db: sqlite3.Connection, packet: str) -> tuple[bytes, bytes]:
    # SQLite's default text decoding error can include the private column contents.
    db.text_factory = bytes.decode
    try:
        row = db.execute(
            "SELECT processing_version, offers_csv, catalog_csv FROM batches WHERE packet = ?",
            (packet,),
        ).fetchone()
    except UnicodeDecodeError:
        raise InvalidStoredBatch("Invalid text in stored batch") from None
    if row is None:
        raise BatchNotFound("Unknown batch")
    version, offers, catalog = row
    if not isinstance(version, str) or not isinstance(offers, bytes) or not isinstance(catalog, bytes):
        raise InvalidStoredBatch("Invalid stored batch types")
    if version != PROCESSING_VERSION:
        raise IncompatibleBatch("Unsupported batch processing version")
    return offers, catalog


def store_batch(database: str | Path, offers_bytes: bytes, catalog_bytes: bytes) -> tuple[str, WriteResult]:
    """Validate before locking. Reuse an existing packet only for the same version and bytes."""
    packet = _prepare(offers_bytes, catalog_bytes)["version"]
    with closing(_connect(database, write=True)) as db, db:
        # Acquire the writer before reading the schema to avoid a read-to-write upgrade.
        db.execute("BEGIN IMMEDIATE")
        _check_store(db)
        inserted = db.execute(
            "INSERT INTO batches (packet, processing_version, offers_csv, catalog_csv) "
            "VALUES (?, ?, ?, ?) ON CONFLICT(packet) DO NOTHING",
            (packet, PROCESSING_VERSION, offers_bytes, catalog_bytes),
        )
        if inserted.rowcount:
            return packet, WriteResult.INSERTED
        if _read_pair(db, packet) != (offers_bytes, catalog_bytes):
            raise InvalidStoredBatch("Stored inputs differ for the same packet")
        return packet, WriteResult.UNCHANGED


def _verified_batch(database: str | Path, packet: str) -> tuple[dict[str, Any], tuple[bytes, bytes]]:
    with closing(_connect(database, write=False)) as db:
        _check_store(db)
        offers, catalog = _read_pair(db, packet)
    try:
        rebuilt = _prepare(offers, catalog)
    except ValueError:
        raise InvalidStoredBatch("Invalid stored CSV inputs") from None
    if rebuilt["version"] != packet:
        raise InvalidStoredBatch("Stored inputs do not match the packet")
    return rebuilt, (offers, catalog)


def load_batch(database: str | Path, packet: str) -> dict[str, Any]:
    """Rebuild a read-only packet from verified originals. Read decisions separately."""
    rebuilt, _ = _verified_batch(database, packet)
    return rebuilt


def record_batch_decision(database: str | Path, packet: str, source: str) -> WriteResult:
    """Validate against the originals, then verify ownership again under the write lock."""
    rebuilt, originals = _verified_batch(database, packet)
    query, payload = prepare_decision(rebuilt, source)
    with closing(_connect(database, write=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        _check_store(db)
        try:
            current = _read_pair(db, packet)
        except BatchNotFound:
            raise InvalidStoredBatch("Batch disappeared during submission") from None
        if current != originals:
            raise InvalidStoredBatch("Stored inputs changed during submission")
        return insert_or_compare(db, packet, query, payload)
