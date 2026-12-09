from __future__ import annotations

import hashlib
from typing import Any


def make_hashed_id(prefix: str, *parts: Any) -> str:
    """``<prefix>-<sha1>``: a stable ID hashed from the parts that identify a record.

    ``None`` parts are skipped, and the items of a list, set or tuple are hashed in
    turn. The prefix scopes the ID, usually to a dataset, so the same parts in
    another dataset give another ID.

    Never pass a personal number (such as an IDNP) as a part: an unkeyed hash of
    one can be reversed by trying every valid number. See ``idschemes.personal``.
    """
    digest = hashlib.sha1(prefix.encode("utf-8"))
    for part in (part for part in parts if part is not None):
        if isinstance(part, (list, set, tuple)):
            for item in part:
                digest.update(str(item).encode("utf-8"))
        else:
            digest.update(str(part).encode("utf-8"))
    return f"{prefix}-{digest.hexdigest()}"
