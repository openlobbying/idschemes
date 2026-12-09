"""Which scheme an ID is written in, and which of several IDs should win.

When records are merged (for example by nomenklatura's resolver), the merged
entity takes the ID that ranks highest, highest first:

1. org-ids (``GB-COH-01234567``, ``MD-IDNO-1003600158022``)
2. hashed personal numbers (``MD-IDNP-<hex digest>``)
3. Wikidata QIDs (``Q42``)
4. nomenklatura cluster IDs (``NK-…``)
5. everything else: dataset hashes, OCIDs, OCD IDs

The weights for 3 to 5 are nomenklatura's own (``Identifier.weight``), so a
resolver can take ``weight()`` as is. As in nomenklatura, an ID with a weight
above 1 is canonical: it can stand for a merged entity. Between IDs of equal
weight, the greater string wins, again as in nomenklatura.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Iterable

from idschemes.nk import is_nk_id
from idschemes.ocd import is_ocd_id
from idschemes.ocds import is_ocid
from idschemes.org_id.ids import is_org_id
from idschemes.personal import is_personal_id
from idschemes.wikidata import is_qid


class Scheme(StrEnum):
    ORG_ID = "org-id"
    PERSONAL = "personal"
    WIKIDATA = "wikidata"
    NK = "nk"
    OCID = "ocid"
    OCD = "ocd"
    OTHER = "other"


WEIGHTS: dict[Scheme, int] = {
    Scheme.ORG_ID: 5,
    Scheme.PERSONAL: 4,
    Scheme.WIKIDATA: 3,
    Scheme.NK: 2,
    Scheme.OCID: 1,
    Scheme.OCD: 1,
    Scheme.OTHER: 1,
}


def scheme_of(identifier: str) -> Scheme:
    """The scheme an ID is written in; ``Scheme.OTHER`` for dataset hashes and the rest."""
    # Personal IDs before org-ids, which they look like.
    if is_personal_id(identifier):
        return Scheme.PERSONAL
    if is_nk_id(identifier):
        return Scheme.NK
    if is_qid(identifier):
        return Scheme.WIKIDATA
    if is_ocid(identifier):
        return Scheme.OCID
    if is_ocd_id(identifier):
        return Scheme.OCD
    if is_org_id(identifier):
        return Scheme.ORG_ID
    return Scheme.OTHER


def weight(identifier: str) -> int:
    """How strongly an ID should win a merge: higher wins. See the module docstring."""
    return WEIGHTS[scheme_of(identifier)]


def is_canonical(identifier: str) -> bool:
    """Whether the ID can stand for a merged entity (its weight is above 1)."""
    return weight(identifier) > 1


def rank_key(identifier: str) -> tuple[int, str]:
    """A sort key: the highest-ranked ID sorts last, as nomenklatura orders them."""
    return (weight(identifier), identifier)


def best_id(identifiers: Iterable[str]) -> str | None:
    """The ID that should win among several, or ``None`` if there are none."""
    return max(identifiers, key=rank_key, default=None)
