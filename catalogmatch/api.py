"""Optional in-process HTTP adapter for batch progress and offer inspection."""

import logging
from pathlib import Path
import re
import secrets
import sqlite3
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, HTTPException, Path as PathParam, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from .batch import project_results
from .batch_store import (
    PROCESSING_VERSION, BatchNotFound, IncompatibleBatch, InvalidBatchStore, InvalidStoredBatch,
    load_batch,
)
from .review import attribute
from .workflow import InvalidStoredDecision, read_decisions


_LOG = logging.getLogger(__name__)
_PACKET = r"^monitor-batch-v1-[0-9a-f]{64}$"
_TOKEN = r"[A-Za-z0-9._~+/-]+=*"


class Output(BaseModel, strict=True, extra="forbid"):
    """Reject unexpected fields and type coercion in successful responses."""


class OfferProgress(Output):
    position: int = Field(ge=1)
    offer_id: str
    status: Literal["pending", "match", "unresolved"]


class BatchProgress(Output):
    packet: str = Field(pattern=_PACKET)
    processing_version: str
    offers: list[OfferProgress]


class Product(Output):
    title: str = Field(alias="<page title>")
    manufacturer: str
    model: str = Field(alias="model name")
    part_number: str = Field(alias="manufacturer part number")
    condition: str
    response_time: str = Field(alias="response time")
    description: str


class ShortlistContext(Output):
    empty_reason: Literal["no_code", "no_title_match", "identifier_conflict", "overflow"] | None
    limit: Literal[3]
    title_match_count: int = Field(ge=0)
    qualified: list[str]
    conflict_fields: list[Literal["manufacturer", "model", "part_number"]]


class Attribute(Output):
    field: Literal["<page title>", "response time", "condition"] | None
    value: str | None


class ComparisonSide(Output):
    response_time: Attribute = Field(alias="response time")
    condition: Attribute


class Comparisons(Output):
    offer: ComparisonSide
    references: dict[str, ComparisonSide]


class OfferInspection(Output):
    packet: str = Field(pattern=_PACKET)
    query: str
    offer: Product
    catalog_order: list[str]
    catalog: dict[str, Product]
    catalog_ids: dict[str, str]
    suggestions: list[str] = Field(max_length=3)
    shortlist_context: ShortlistContext
    comparisons: Comparisons


class ErrorDetail(BaseModel):
    code: str


class ErrorResponse(BaseModel):
    error: ErrorDetail


def _comparison_side(record):
    return {field: attribute(record, field) for field in ("response time", "condition")}


def _error(request: Request, status: int, code: str, headers: dict[str, str] | None = None) -> JSONResponse:
    route = getattr(request.scope.get("route"), "path", "<unmatched>")
    _LOG.info("%s %s %s", route, status, code)
    return JSONResponse(
        {"error": {"code": code}}, status_code=status,
        headers={"Cache-Control": "no-store", **(headers or {})},
    )


def _handler(status: int, code: str):
    async def handle(request: Request, exc) -> JSONResponse:
        headers = {}
        if status == 401:
            headers["WWW-Authenticate"] = "Bearer"
        elif status == 405:
            headers["Allow"] = exc.headers["Allow"]
        return _error(request, status, code, headers)

    return handle


async def _database_error(request: Request, exc: sqlite3.Error) -> JSONResponse:
    # Extended SQLite results retain the primary error in the low byte.
    primary = getattr(exc, "sqlite_errorcode", 0) & 0xFF
    if primary == sqlite3.SQLITE_BUSY:
        return _error(request, 503, "store_busy")
    if primary in (sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB):
        return _error(request, 500, "invalid_stored_data")
    return _error(request, 500, "store_failure")


def create_app(database: str | Path, token: str) -> FastAPI:
    """Bind one existing local store and a caller-generated random bearer secret."""
    if not database or not str(database).strip():
        raise ValueError("A local store path is required")
    if not isinstance(token, str) or not re.fullmatch(_TOKEN, token):
        raise ValueError("A bearer token is required")
    store = Path(database).resolve()
    expected = token.encode("ascii")

    app = FastAPI(
        title="CatalogMatch batch review", version="1", openapi_url=None,
        redirect_slashes=False, debug=False,
        exception_handlers={
            400: _handler(400, "invalid_parameters"),
            401: _handler(401, "unauthorized"),
            404: _handler(404, "not_found"),
            405: _handler(405, "method_not_allowed"),
            RequestValidationError: _handler(400, "invalid_parameters"),
            BatchNotFound: _handler(404, "not_found"),
            IncompatibleBatch: _handler(409, "incompatible_batch"),
            InvalidStoredBatch: _handler(500, "invalid_stored_data"),
            InvalidStoredDecision: _handler(500, "invalid_stored_data"),
            InvalidBatchStore: _handler(500, "invalid_stored_data"),
            sqlite3.Error: _database_error,
            Exception: _handler(500, "internal_error"),
        },
    )

    async def check_request(
        request: Request,
        credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))],
    ) -> None:
        # HTTPBearer normalizes whitespace and sees only the first header.
        headers = request.headers.getlist("authorization")
        if (
            credentials is None or len(headers) != 1
            or not re.fullmatch(r"(?i:Bearer) +" + _TOKEN, headers[0])
            or not secrets.compare_digest(credentials.credentials.encode("ascii"), expected)
        ):
            raise HTTPException(401)
        async for chunk in request.stream():
            if chunk:
                raise HTTPException(400)

    errors = {status: {"model": ErrorResponse} for status in (400, 401, 404, 409, "4XX", 500, 503)}

    @app.get("/v1/batches/{packet}", dependencies=[Depends(check_request)], responses=errors)
    def progress(packet: Annotated[str, PathParam(pattern=_PACKET)], response: Response) -> BatchProgress:
        rebuilt = load_batch(store, packet)
        decisions = read_decisions(rebuilt, store)
        results = project_results(rebuilt, decisions)
        response.headers["Cache-Control"] = "no-store"
        return BatchProgress(
            packet=results["packet"],
            processing_version=PROCESSING_VERSION,
            offers=[
                OfferProgress(position=i, offer_id=row["offer_id"], status=row["status"])
                for i, row in enumerate(results["results"], start=1)
            ],
        )

    @app.get(
        "/v1/batches/{packet}/offers/{position}", dependencies=[Depends(check_request)], responses=errors,
    )
    def inspect_offer(
        packet: Annotated[str, PathParam(pattern=_PACKET)],
        position: Annotated[str, PathParam(pattern=r"^[1-9][0-9]*$")],
        response: Response,
    ) -> OfferInspection:
        rebuilt = load_batch(store, packet)
        order = rebuilt["query_order"]
        # Bound decimal conversion even for a very long, syntactically valid position.
        if len(position) > len(str(len(order))):
            raise HTTPException(404)
        index = int(position) - 1
        if index >= len(order):
            raise HTTPException(404)
        query = order[index]
        case = rebuilt["cases"][query]
        catalog = case["catalog"]
        ids = case["catalog_ids"]
        if catalog.keys() != ids.keys():
            raise ValueError("Inconsistent catalog aliases")

        response.headers["Cache-Control"] = "no-store"
        return OfferInspection(
            packet=rebuilt["version"], query=query, offer=case["offer"],
            catalog_order=list(ids), catalog=catalog, catalog_ids=ids,
            suggestions=case["suggestions"], shortlist_context=case["shortlist_context"],
            comparisons=Comparisons(
                offer=_comparison_side(case["offer"]),
                references={alias: _comparison_side(record) for alias, record in catalog.items()},
            ),
        )

    return app
