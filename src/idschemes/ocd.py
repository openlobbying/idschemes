"""Open Civic Data identifiers (OCD IDs), such as ``ocd-division/country:md/raion:ialoveni``.

An OCD ID is ``ocd-<type>/<data>``. See
https://open-civic-data.readthedocs.io/en/latest/ocdids.html

- Divisions (``ocd-division``) are a path of ``<type>:<id>`` segments that starts
  with ``country:<ISO 3166-1 alpha-2 code>``. A type is lowercase letters and
  underscores. An ID is lowercase letters (any script), digits, ``.``, ``-``,
  ``_`` and ``~``: spaces become underscores and other characters tildes.
- Jurisdictions (``ocd-jurisdiction``) are a division's path and a trailing type,
  such as ``…/legislature``. The standard calls this format not fully formalised,
  so it is recognised loosely.
- People and organisations (``ocd-person``, ``ocd-organization``) are UUIDs.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

OCD_RE = re.compile(r"^ocd-(?P<type>[a-z_]+)/(?P<data>\S+)$")
SEGMENT_TYPE_RE = re.compile(r"^[a-z_]+$")
COUNTRY_RE = re.compile(r"^[a-z]{2}$")
UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")
UUID_TYPES = frozenset({"person", "organization"})
ID_PUNCTUATION = frozenset(".-_~")


@dataclass(frozen=True, slots=True)
class ParsedOcdId:
    type: str
    data: str

    def __str__(self) -> str:
        return f"ocd-{self.type}/{self.data}"


def _is_id_char(char: str) -> bool:
    return (char.isalpha() and char == char.lower()) or char in "0123456789" or char in ID_PUNCTUATION


def _is_division_path(path: str) -> bool:
    segments = path.split("/")
    for index, segment in enumerate(segments):
        kind, sep, value = segment.partition(":")
        if not sep or not SEGMENT_TYPE_RE.match(kind) or not value:
            return False
        if not all(_is_id_char(char) for char in value):
            return False
        if index == 0 and (kind != "country" or not COUNTRY_RE.match(value)):
            return False
    return True


def parse_ocd_id(identifier: str) -> ParsedOcdId | None:
    """Split a valid OCD ID into its type and data; ``None`` if it isn't one."""
    match = OCD_RE.match(identifier.strip())
    if match is None:
        return None
    parsed = ParsedOcdId(type=match.group("type"), data=match.group("data"))
    if parsed.type == "division" and not _is_division_path(parsed.data):
        return None
    if parsed.type == "jurisdiction":
        path, _, kind = parsed.data.rpartition("/")
        if not path or not _is_division_path(path) or not SEGMENT_TYPE_RE.match(kind):
            return None
    if parsed.type in UUID_TYPES and not UUID_RE.match(parsed.data):
        return None
    return parsed


def is_ocd_id(identifier: str) -> bool:
    return identifier.startswith("ocd-") and parse_ocd_id(identifier) is not None


def normalize_ocd_segment_id(value: str) -> str:
    """A division segment's ID: lowercase, spaces as ``_``, other invalid characters as ``~``."""
    text = "_".join(str(value).strip().lower().split())
    return "".join(char if _is_id_char(char) else "~" for char in text)


def make_ocd_division(country: str, *segments: tuple[str, str]) -> str:
    """A division ID from a country code and ``(type, id)`` segments, outermost first.

    >>> make_ocd_division("MD", ("raion", "Anenii Noi"))
    'ocd-division/country:md/raion:anenii_noi'

    Raises ``ValueError`` for a country that isn't two letters, a segment type
    that isn't lowercase letters and underscores, or an empty segment ID.
    """
    code = country.strip().lower()
    if not COUNTRY_RE.match(code):
        raise ValueError(f"Not an ISO 3166-1 alpha-2 country code: {country!r}")
    parts = [f"country:{code}"]
    for kind, value in segments:
        if not SEGMENT_TYPE_RE.match(kind):
            raise ValueError(f"Not an OCD division type: {kind!r}")
        segment_id = normalize_ocd_segment_id(value)
        if not segment_id:
            raise ValueError(f"Empty ID for OCD division type {kind!r}")
        parts.append(f"{kind}:{segment_id}")
    return "ocd-division/" + "/".join(parts)
