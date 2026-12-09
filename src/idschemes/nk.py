"""nomenklatura's cluster IDs, such as ``NK-6Y3pnBbe9LXNcrsdTmLJAE``.

nomenklatura makes them when it merges entities, so there is nothing to build
here: only recognise them.
"""

from __future__ import annotations

NK_PREFIX = "NK-"


def is_nk_id(identifier: str) -> bool:
    """Whether the ID is a nomenklatura cluster ID.

    The same test as nomenklatura's ``Identifier``: the ``NK-`` prefix.
    """
    return identifier.startswith(NK_PREFIX) and len(identifier) > len(NK_PREFIX)
