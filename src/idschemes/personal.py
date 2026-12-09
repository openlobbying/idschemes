"""IDs for people made from personal numbers, such as Moldova's IDNP.

A personal number must never be an entity ID, nor be hashed without a key: there
are few enough valid numbers to hash them all and look the hash up. The identity
policy allows matching on them only through a keyed hash (HMAC) with managed keys,
once publication and restricted matching have been decided. Until then this module
recognises such IDs, ``<scheme>-<hex digest>``, so they can be ranked, but doesn't
build them.

Each personal scheme also looks like an org-id (``MD-IDNP-…``), so ``is_org_id``
rejects them, and ``make_org_id`` refuses to put a personal number in an ID.
"""

from __future__ import annotations

import re

# Schemes of national personal numbers. Not organisation registers, so not in
# org-id.guide, but written the same way.
PERSONAL_SCHEMES = frozenset({"MD-IDNP"})

# A hex digest of at least 128 bits: SHA-1 or longer.
_DIGEST = r"[0-9a-f]{32,128}"


def personal_scheme(identifier: str) -> str | None:
    """The personal scheme an ID is written in (hashed or not), or ``None``."""
    for scheme in PERSONAL_SCHEMES:
        if identifier.startswith(f"{scheme}-"):
            return scheme
    return None


def is_personal_id(identifier: str) -> bool:
    """Whether the ID is a hashed personal number, such as ``MD-IDNP-<hex digest>``.

    A raw number (``MD-IDNP-2003600158029``) is not: it should never be an ID.
    """
    scheme = personal_scheme(identifier)
    if scheme is None:
        return False
    return re.fullmatch(_DIGEST, identifier[len(scheme) + 1 :]) is not None


def is_personal_scheme(register: str) -> bool:
    return register.strip().upper() in PERSONAL_SCHEMES
