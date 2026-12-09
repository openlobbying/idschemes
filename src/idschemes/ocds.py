"""Open Contracting IDs (OCIDs), such as ``ocds-b3wdp1-MD-1772632383919``.

An OCID is a publisher's registered prefix (``ocds-`` and six lowercase letters
or digits) and the publisher's own ID for the contracting process. See
https://standard.open-contracting.org/latest/en/schema/identifiers/

The standard sets no rules for the publisher's part, and OCIDs are
case-sensitive, so it is kept as given apart from surrounding whitespace.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

PREFIX_RE = re.compile(r"^ocds-[a-z0-9]{6}$")
OCID_RE = re.compile(r"^(?P<prefix>ocds-[a-z0-9]{6})-(?P<local_id>\S+)$")


@dataclass(frozen=True, slots=True)
class ParsedOcid:
    prefix: str
    local_id: str

    def __str__(self) -> str:
        return f"{self.prefix}-{self.local_id}"


def parse_ocid(identifier: str) -> ParsedOcid | None:
    match = OCID_RE.match(identifier.strip())
    if match is None:
        return None
    return ParsedOcid(prefix=match.group("prefix"), local_id=match.group("local_id"))


def is_ocid(identifier: str) -> bool:
    return OCID_RE.match(identifier) is not None


def make_ocid(prefix: str, local_id: object) -> str | None:
    """An OCID from a publisher's prefix (``ocds-b3wdp1`` or ``b3wdp1``) and its own ID.

    Returns ``None`` if the local ID is empty or contains whitespace. Raises
    ``ValueError`` for a prefix that isn't six lowercase letters or digits.
    """
    prefix = prefix.strip()
    if not prefix.startswith("ocds-"):
        prefix = f"ocds-{prefix}"
    if PREFIX_RE.match(prefix) is None:
        raise ValueError(f"Not an OCDS prefix: {prefix!r}")
    if local_id is None:
        return None
    text = str(local_id).strip()
    if not text or any(char.isspace() for char in text):
        return None
    return f"{prefix}-{text}"
