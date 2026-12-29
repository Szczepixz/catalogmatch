"""Bounded request bodies for the optional in-process API."""

import logging
import re

from fastapi import HTTPException, Request
from python_multipart import MultipartParser
from python_multipart.exceptions import FormParserError

from .batch_store import MAX_CSV_BYTES, BatchLimitExceeded
from .decision_json import InvalidJSON


MAX_BODY_BYTES = 144 * 1024
MAX_DECISION_BYTES = 512 * 1024
_TOKEN = r"[!#$%&'*+.^_`|~0-9A-Za-z-]+"
_MEDIA = re.compile(rf"{_TOKEN}/{_TOKEN}")
_PARAMETER = re.compile(
    rf'[ \t]*;[ \t]*({_TOKEN})[ \t]*=[ \t]*'
    rf'({_TOKEN}|"(?:[^"\\\x00-\x08\x0a-\x1f\x7f]|\\[\t\x20-\x7e\x80-\xff])*")'
)
_BOUNDARY = re.compile(r"[0-9A-Za-z'()+_,./:=? -]{1,70}")
# 0.0.37 includes offending bytes in warnings. Leave shared loggers untouched.
_SILENT = logging.Logger(__name__ + ".parser")
_SILENT.propagate = False
_SILENT.addHandler(logging.NullHandler())


class InvalidMultipart(ValueError):
    """The request does not contain exactly two complete file parts."""


def _parameters(value: str, required: set[str] | None = None) -> tuple[str, dict[str, str]]:
    value = value.strip(" \t")
    main = value.partition(";")[0]
    params = {}
    pos = len(main)
    while pos < len(value):
        match = _PARAMETER.match(value, pos)
        if not match:
            raise InvalidMultipart
        key, item = match.groups()
        key = key.lower()
        if key in params or "*" in key or (required is not None and key not in required):
            raise InvalidMultipart
        if item.startswith('"'):
            item = re.sub(r"\\(.)", r"\1", item[1:-1])
        params[key] = item
        pos = match.end()
    if required is not None and params.keys() != required:
        raise InvalidMultipart
    return main.rstrip(" \t").lower(), params


def _boundary(request: Request) -> bytes:
    types = request.headers.getlist("content-type")
    if not types or "content-encoding" in request.headers:
        raise HTTPException(415)
    if len(types) != 1:
        raise InvalidMultipart
    value = types[0]
    if value.partition(";")[0].strip(" \t").lower() != "multipart/form-data":
        raise HTTPException(415)
    _, params = _parameters(value, {"boundary"})
    boundary = params["boundary"]
    if not _BOUNDARY.fullmatch(boundary) or boundary.endswith(" "):
        raise InvalidMultipart
    return boundary.encode("ascii")


def _length(request: Request, maximum: int) -> int | None:
    lengths = request.headers.getlist("content-length")
    if not lengths:
        return None
    raw = lengths[0].strip(" \t")
    if len(lengths) != 1 or not re.fullmatch("[0-9]+", raw):
        raise HTTPException(400)
    digits = raw.lstrip("0") or "0"
    limit = str(maximum)
    if (len(digits), digits) > (len(limit), limit):
        raise BatchLimitExceeded
    return int(digits)


async def _chunks(request: Request, maximum: int, declared: int | None, disconnect: type[ValueError]):
    total = 0
    while True:
        message = await request.receive()
        if message["type"] != "http.request":
            raise disconnect("Incomplete request")
        chunk = message.get("body", b"")
        total += len(chunk)
        if total > maximum:
            raise BatchLimitExceeded
        yield chunk
        if not message.get("more_body", False):
            break
    if declared is not None and total != declared:
        raise HTTPException(400)


async def read_decision(request: Request) -> str:
    """Keep JSON member order and duplicates intact for the strict workflow decoder."""
    types = request.headers.getlist("content-type")
    if len(types) != 1 or "content-encoding" in request.headers or not re.fullmatch(
        r'application/json(?:[ \t]*;[ \t]*charset[ \t]*=[ \t]*(?:utf-8|"utf-8"))?',
        types[0].strip(" \t"), re.ASCII | re.IGNORECASE,
    ):
        raise HTTPException(415)
    declared = _length(request, MAX_DECISION_BYTES)
    body = bytearray()
    async for chunk in _chunks(request, MAX_DECISION_BYTES, declared, InvalidJSON):
        body.extend(chunk)
    try:
        # Passing bytes to json.loads would enable UTF-16/32 detection and strip a BOM.
        return body.decode("utf-8")
    except UnicodeDecodeError:
        raise InvalidJSON("Invalid UTF-8") from None


class _Parts:
    def __init__(self, boundary: bytes):
        self.boundary = boundary
        self.marker = b"\r\n--" + boundary + b"--"
        self.tail = b""
        self.files: dict[str, bytearray] = {}
        self.completed = 0
        self.ended = False
        self.field = bytearray()
        self.value = bytearray()

    def begin(self):
        if self.completed == 2:
            raise InvalidMultipart
        self.role = None
        self.has_type = False

    def header_field(self, data, start, end):
        self.field.extend(data[start:end])
        self.last_field_end = end

    def header_value(self, data, start, end):
        self.value.extend(data[start:end])

    def header_end(self):
        field = self.field.decode("ascii").lower()
        value = self.value.decode("latin-1")
        self.field.clear()
        self.value.clear()
        if re.search(r"[\x00-\x08\x0a-\x1f\x7f]", value):
            raise InvalidMultipart
        if field == "content-disposition":
            main, params = _parameters(value, {"name", "filename"})
            if (
                self.role is not None or main != "form-data" or not params["filename"]
                or params["name"] not in ("offers", "catalog") or params["name"] in self.files
            ):
                raise InvalidMultipart
            self.role = params["name"]
        elif field == "content-type":
            main, _ = _parameters(value)
            if self.has_type or not _MEDIA.fullmatch(main) or main.startswith("multipart/"):
                raise InvalidMultipart
            self.has_type = True
        elif field in ("content-encoding", "content-transfer-encoding", "transfer-encoding"):
            raise InvalidMultipart

    def headers_finished(self):
        if self.role is None:
            raise InvalidMultipart
        self.files[self.role] = bytearray()

    def data(self, data, start, end):
        target = self.files[self.role]
        if end - start > MAX_CSV_BYTES - len(target):
            raise BatchLimitExceeded
        target.extend(data[start:end])

    def part_end(self):
        self.completed += 1

    def end(self):
        if self.completed != 2:
            raise InvalidMultipart
        self.ended = True

    def parser(self) -> MultipartParser:
        parser = MultipartParser(self.boundary, {
            "on_part_begin": self.begin, "on_header_field": self.header_field,
            "on_header_value": self.header_value, "on_header_end": self.header_end,
            "on_headers_finished": self.headers_finished, "on_part_data": self.data,
            "on_part_end": self.part_end, "on_end": self.end,
        })
        parser.logger = _SILENT
        return parser

    def feed(self, parser: MultipartParser, chunk: bytes) -> None:
        if not chunk:
            return
        if self.ended:
            if len(self.tail) + len(chunk) > 2:
                raise InvalidMultipart
            self.tail += chunk
        else:
            self.last_field_end = 0
            try:
                if parser.write(chunk) != len(chunk):
                    raise InvalidMultipart
            except FormParserError:
                raise InvalidMultipart from None
            if not self.ended:
                keep = len(self.marker) - 1
                self.tail = (self.tail + chunk[-keep:])[-keep:]
                return
            self.tail = self._suffix(chunk)
        if self.tail not in (b"", b"\r", b"\r\n"):
            raise InvalidMultipart

    def _suffix(self, chunk: bytes) -> bytes:
        # on_end has no offset. Find the first close, even across a split, but
        # skip header names that happen to start with the same sequence.
        size = len(self.marker)
        if not self.last_field_end:
            overlap = self.tail + chunk[:size - 1]
            start = overlap.find(self.marker)
            if start >= 0:
                after = start + size - len(self.tail)
                if len(chunk) - after > 2:
                    raise InvalidMultipart
                return chunk[after:]
        start = chunk.find(self.marker, self.last_field_end)
        if start < 0 or len(chunk) - start - size > 2:
            raise InvalidMultipart
        return chunk[start + size:]


async def read_upload(request: Request) -> tuple[bytes, bytes]:
    """Consume one ASGI stream after authentication, without caching the body."""
    boundary = _boundary(request)
    declared = _length(request, MAX_BODY_BYTES)
    parts = _Parts(boundary)
    parser = parts.parser()
    try:
        async for chunk in _chunks(request, MAX_BODY_BYTES, declared, InvalidMultipart):
            parts.feed(parser, chunk)
        try:
            parser.finalize()
        except FormParserError:
            raise InvalidMultipart from None
        if not parts.ended or parts.tail == b"\r":
            raise InvalidMultipart
        return bytes(parts.files["offers"]), bytes(parts.files["catalog"])
    finally:
        parts.files.clear()
        parts.field.clear()
        parts.value.clear()
        parser.close()
