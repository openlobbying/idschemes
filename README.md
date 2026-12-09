# idschemes

`idschemes` creates, recognises, validates and ranks the identifiers that entities
are given across datasets. It was called `org-id`, and still handles
[`org-id.guide`](https://org-id.guide) organisation identifiers, now as one scheme
among several:

| Scheme | Example | Recognise | Make |
| --- | --- | --- | --- |
| [org-id](https://org-id.guide) | `GB-COH-01234567`, `MD-IDNO-1003600158022` | `is_org_id`, `parse_org_id` | `make_org_id`, `make_id` |
| Wikidata QID | `Q42` | `is_qid` | `normalize_qid` |
| nomenklatura cluster ID | `NK-6Y3pnBbe9LXNcrsdTmLJAE` | `is_nk_id` | (nomenklatura makes them) |
| [OCID](https://standard.open-contracting.org/latest/en/schema/identifiers/) | `ocds-b3wdp1-MD-1772632383919` | `is_ocid`, `parse_ocid` | `make_ocid` |
| [OCD ID](https://open-civic-data.readthedocs.io/en/latest/ocdids.html) | `ocd-division/country:md/raion:ialoveni` | `is_ocd_id`, `parse_ocd_id` | `make_ocd_division` |
| Hashed personal number | `MD-IDNP-<hex digest>` | `is_personal_id` | (not yet, see below) |
| Dataset hash | `md-asp-<sha1>` | | `make_hashed_id`, `make_id` |

## Documentation

How the projects that use org-id give entities their IDs:

- [docs/README.md](docs/README.md): the identity policy. Which ID an entity
  gets, and when two records may be treated as the same organisation or
  person. Read it before writing a crawler.
- [docs/entity-ids.md](docs/entity-ids.md): making stable IDs with
  [muckrake](https://github.com/openlobbying/muckrake), and changing them.

## Install

```bash
uv pip install idschemes
```

## Usage

```python
from idschemes import Registry, make_id, make_org_id, parse_org_id

registry = Registry.default()

entry = registry.get("GB-COH")
assert entry is not None
assert entry.code == "GB-COH"

identifier = make_org_id("16957965", register="GB-COH", registry=registry)
assert identifier == "GB-COH-16957965"

fallback = make_id("openlobbying", "Samizdata Ltd", reg_nr=None)

parsed = parse_org_id("GB-COH-16957965")
assert parsed.scheme == "GB-COH"
assert parsed.identifier == "16957965"
```

Registration numbers are validated for some registers, and `make_org_id` returns `None` for an invalid one:

- `GB-COH`: Companies House company numbers, zero-padded to 8 characters.
- `MD-IDNO`: Moldovan IDNOs, 13 digits starting with 1 and with a valid check digit.
  Personal numbers (IDNPs) have the same format but start with 0 or 2, and are rejected.

If a register is missing from the bundled `org-id.guide` list, creation still proceeds and emits a warning. Deprecated registers also continue with a warning.

## Ranking

When records are merged, the merged entity should take the strongest ID.
`weight()` gives each ID's rank, highest wins:

| Weight | Scheme |
| --- | --- |
| 5 | org-id |
| 4 | hashed personal number |
| 3 | Wikidata QID |
| 2 | nomenklatura `NK-` ID |
| 1 | everything else: dataset hashes, OCIDs, OCD IDs |

Weights 1 to 3 are nomenklatura's own, so a resolver can use `weight()` in place
of its `Identifier.weight`. An ID weighing more than 1 is canonical
(`is_canonical()`), and between equal weights the greater string wins.

```python
from idschemes import Scheme, best_id, scheme_of, weight

assert scheme_of("ocds-b3wdp1-MD-1772632383919") == Scheme.OCID
assert weight("MD-IDNO-1003602023531") > weight("Q42") > weight("NK-6Y3pnBbe9LXNcrsdTmLJAE")
assert best_id(["NK-6Y3pnBbe9LXNcrsdTmLJAE", "Q42", "md-asp-0f3a"]) == "Q42"
```

## OCIDs and OCD IDs

```python
from idschemes import make_ocd_division, make_ocid

assert make_ocid("b3wdp1", "MD-1772632383919") == "ocds-b3wdp1-MD-1772632383919"
assert make_ocd_division("MD", ("raion", "Anenii Noi")) == "ocd-division/country:md/raion:anenii_noi"
```

## Personal numbers

A personal number, such as a Moldovan IDNP, is never an ID, and is never hashed
without a key: there are few enough valid numbers to hash them all.
`make_org_id(..., register="MD-IDNP")` raises `ValueError`, and `is_org_id`
rejects `MD-IDNP-…`. Hashed personal IDs (`MD-IDNP-<hex digest>`) are recognised
and ranked, but not made until the keyed hashing the
[identity policy](docs/README.md#sensitive-identifiers) asks for is decided.

## Search

```python
registry = Registry.default()

gb_company_lists = registry.search(country="GB", structure="company")
best_gb_company_list = registry.best(country="GB", structure="company")
```

`search()` sorts higher-quality entries first.

## Refreshing the bundled snapshot

Fetch a fresh copy of `download.json` and write it to a file:

```bash
uv run idschemes-refresh ./download.json
```

To update the bundled package snapshot in this repo:

```bash
uv run idschemes-refresh ./src/idschemes/org_id/data/download.json
```

## Development

```bash
uv run pytest
```

## Publishing

This repo includes a GitHub Actions workflow at `.github/workflows/publish.yml`.

It will:

- run the test suite
- build the package with `uv build`
- publish to PyPI when you push a tag like `v0.1.0`