"""Wikidata item IDs (QIDs), such as ``Q42``.

The same rules as ``rigour.ids.wikidata``, which nomenklatura uses to rank QIDs,
without depending on rigour.
"""

from __future__ import annotations

import re

QID_RE = re.compile(r"^Q\d+$")


def is_qid(identifier: str) -> bool:
    """Whether the text is a Wikidata QID, exactly as written (``Q42``)."""
    return identifier.startswith("Q") and QID_RE.match(identifier) is not None


def normalize_qid(value: str) -> str | None:
    """A QID from a QID or a Wikidata URL (``https://www.wikidata.org/wiki/Q42``).

    Returns ``None`` if there is no QID.
    """
    text = value.rsplit("/", 1)[-1].strip().upper()
    if QID_RE.match(text) is None:
        return None
    return text
