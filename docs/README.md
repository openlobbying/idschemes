# Entity identifiers and identity resolution

> The identity policy for every crawler that uses idschemes (formerly org-id): the Moldovan
> crawlers behind litmus and plebiscit
> ([samizdata-co/crawlers](https://github.com/samizdata-co/crawlers)) and
> OpenLobbying's. It was written for cine.md (litmus's earlier name), so its
> examples are Moldovan (the IDNO); the rules apply to every register. How to
> make and change IDs with muckrake is in [entity-ids.md](entity-ids.md).
>
> The `md_enterprises` and `md_nonprofits` crawlers follow it, with these
> differences, each a decision to revisit:
>
> - **Shared IDNOs.** The policy says a shared IDNO should give a shared ID. In
>   the register, 33 IDNOs appear on several rows that are clearly different
>   enterprises (e.g. a branch and an unrelated SRL), so the crawler gives
>   those rows hashed IDs instead of merging them. 15 pairs of old rows
>   without an IDNO also share their registration date and name; those get an
>   ID from the whole row, which changes when the row does. See
>   [its README](https://github.com/samizdata-co/crawlers/blob/develop/datasets/md_enterprises/README.md#ids).
> - **IDNO validation** is done by idschemes, as below: an IDNO must have 13
>   digits and a valid check digit (all 283,598 in the two registers do).
>   Shorter values in the enterprise register's "IDNO/ Cod fiscal" column are
>   old fiscal codes, kept as `taxNumber` only.
> - **`registrationNumber`** holds the bare IDNO (`1003600158022`), not the
>   `MD-IDNO-*` ID, so it matches what users type.
> - **`original_value`** isn't set: the crawler emits values as the source has
>   them, apart from whitespace and dates.
> - **Personal numbers in IDNO fields.** A person's IDNP has the same 13 digits
>   and check digit as an IDNO, but starts with 0 or 2. Since org-id 0.3.0, an
>   IDNO must start with 1. `md_mtender` withholds any identifier holding
>   another number of 12 or more digits as possibly personal. The enterprise register has one such row,
>   a peasant farm under `2008032005770`. Its `taxNumber` still publishes that
>   number: a decision to make.

## Purpose

This document defines how our crawlers create stable entity IDs and decides when records from different sources describe the same organisation or individual.

The central principle is:

> Create identifiers from source evidence. Do not turn similarity into asserted identity.

Identity errors have asymmetric costs. A missed match produces duplicate profiles that can be reconciled later. A false match can attribute ownership, political finance, contracts, sanctions or allegations to the wrong entity. For a public-interest database, avoiding false merges is more important than maximizing recall.

## Three concepts that must remain separate

### 1. Source entity ID

The stable ID a crawler assigns to a record or entity as represented by one source. It is created by a crawler and stored in FtM statements as `entity_id`.

Examples:

- `MD-IDNO-1003600158022`
- a dataset-scoped hash based on an official's source profile ID
- a dataset-scoped director occurrence linked to one company

### 2. Published identifier

An identifier asserted by the source, stored in an appropriate FtM property such as `registrationNumber`, `taxNumber`, `idNumber`, `recordId` or `programId`.

A value can be useful source metadata without being suitable as a public entity ID. Sensitive personal identifiers must not be published merely because they are stable.

### 3. Canonical ID

The ID selected by nomenklatura after two or more source entities have been determined to represent the same real-world entity. Resolver decisions add `canonical_id` without destroying source IDs or provenance.

Creating the same deterministic source ID from a shared official identifier is acceptable. Otherwise, cross-source identity should be handled explicitly through resolver decisions rather than by making unrelated crawlers coincidentally hash the same name.

## General ID requirements

All entity ID recipes must be:

- **stable:** unchanged source records produce unchanged IDs;
- **deterministic:** the same inputs always produce the same ID;
- **source-backed:** inputs come from identifiers or context present in the source;
- **namespaced:** weak or local keys cannot collide across datasets;
- **independent of mutable presentation:** avoid current names, addresses, status and titles when a stable key exists;
- **documented and tested:** each dataset README explains its key recipe, and fixtures assert exact IDs;
- **privacy-preserving:** public IDs must not expose or make sensitive identifiers guessable.

Never use database row order, download timestamps or random UUIDs for repeatable crawled entities.

## Identifier preference order

Use the first available rung that is trustworthy:

1. a recognized, public, stable register identifier;
2. another stable person/organisation ID explicitly assigned by the source;
3. a stable source record ID or canonical source URL;
4. a dataset-scoped composite key made from immutable source context;
5. an occurrence-scoped ID when the source does not support entity-level identity.

A normalized name alone is not an acceptable cross-source identifier for either organisations or people.

# Organisations

## Registered Moldovan legal entities

Use the official IDNO through the `org-id` register code `MD-IDNO`:

```python
company.id = dataset.make_id(reg_nr=idno, register="MD-IDNO")
company.add("registrationNumber", company.id)
company.add("taxNumber", idno)
```

Expected entity ID:

```text
MD-IDNO-1003600158022
```

Implementation rules:

- pass the original textual value to `idschemes`; do not convert it through a numeric type that may alter leading zeroes;
- normalize and validate using `idschemes`, not a crawler-specific formatter;
- map a procurement or third-party identifier to `MD-IDNO` only when its scheme or source documentation establishes that it is an IDNO;
- do not infer IDNO status merely because a value has the expected number of digits;
- quarantine or log malformed values and fall back to a source-scoped ID rather than minting a false `MD-IDNO-*` ID;
- preserve the raw identifier as `original_value` where the statement API permits it.

Companies, non-profits, political parties and public bodies may all have IDNOs. The identifier establishes legal identity, while the FtM schema describes the entity's nature. A shared IDNO should normally produce a shared source entity ID, but incompatible schema claims under one ID must fail validation and be investigated rather than silently combined.

An IDNO survives changes of name, address, directors and status. Those mutable values must not be included in the entity ID.

## Foreign registered organisations

When a source explicitly supplies a foreign register and number, use its recognized `org-id` scheme, such as `GB-COH`, through the same `Dataset.make_id` mechanism.

Do not guess the register from formatting alone. If the register is unknown, retain the identifier as source metadata and use a dataset-scoped entity ID.

## Public bodies and other organisations without IDNO

Use, in order:

1. an official registry or source organisation ID;
2. a stable identifier in an OCDS `identifier` object whose scheme is documented;
3. the organisation's stable source page or record ID;
4. a dataset-scoped composite based on immutable administrative context.

Example:

```python
public_body.id = dataset.make_id("public-body", source_body_id)
```

Do not use the current organisation name alone. Ministries and agencies can be renamed, split or reorganised, while unrelated local bodies can share generic names.

Model succession, parent/subordinate relationships and name changes as facts. Do not solve institutional history by reusing one name-derived ID across every incarnation.

## Procurement organisations

OCDS records can contain buyer, procuring entity, tenderer and supplier identifiers. For each identifier:

1. inspect `scheme`, `id`, `legalName` and source documentation;
2. map to `MD-IDNO` only when the scheme is authoritative;
3. otherwise mint a source-scoped ID from the OCDS organisation identifier;
4. retain legal name and all original identifier metadata;
5. send apparent matches to registered companies through deterministic IDNO matching or candidate generation.

An OCID identifies a contracting process, not an organisation. It must never be used as the supplier or buyer's entity ID.

## Organisations with no usable source ID

When a source supplies only a name, create a source- or occurrence-scoped entity:

```python
organisation.id = dataset.make_id(
    "organisation-occurrence",
    source_record_id,
    source_field,
)
```

If there is no stable source record ID, use the narrowest stable context available and document the limitation. Do not make the ID global by hashing only a cleaned organisation name.

Two organisations with the same normalized name remain separate until an official identifier or reviewed resolution connects them.

## Organisation auto-merge policy

Automatic canonicalization is allowed when:

- both records carry the same valid identifier from the same recognized register; or
- the source explicitly states that one stable organisation ID refers to both records.

Name, address, phone, website, directors and legal form can generate or rank candidates but should not independently trigger a merge. Even combinations such as name plus address can reflect copied contact details, branches or related companies.

Conflicting official identifiers are a blocking conflict, not a fuzzy-matching problem.

# Individuals

## Default policy

Most Moldovan sources do not provide a safe, stable, public identifier for individuals. Therefore:

> Individuals are source-scoped by default and are never merged across sources on name alone.

This deliberately creates duplicate records for some real people. Fragmentation is visible and reversible; false attribution is not.

## Source-assigned person identifiers

Use a stable source person ID when it genuinely identifies a person across records within that source, for example:

- an official parliament member profile ID;
- a stable candidate or office-holder ID;
- a public declaration system's declarant ID, if its semantics are verified;
- another persistent person record key documented by the publisher.

Example:

```python
person.id = dataset.make_id("official", source_person_id)
```

Verify that the value identifies the person rather than a declaration, candidacy, transaction, mandate or document. Those event-level values belong on the relationship or document entity.

A source-local person ID does not automatically match a different source's local ID. Nomenklatura still handles the cross-source decision.

## Occurrence-scoped individuals

When the source names a person but does not identify them independently, create an ID for the occurrence or the narrow source context.

### Company-register directors, founders and owners

Prefer a stable person key supplied by the register. If none exists, scope the person to the registered organisation and normalized source name:

```python
person.id = dataset.make_id("director", company.id, normalized_name)
```

The `Directorship` ID separately includes its source record and, where necessary, dates or role information.

Consequences:

- the same named director at two companies initially becomes two source entities;
- repeated snapshots for the same named director at one company can remain stable;
- two different people with the same name at one company may still be indistinguishable if the source provides no discriminating information.

If the source itself cannot distinguish two same-name occurrences, the crawler must record that limitation rather than invent an identity. Avoid row numbers as disambiguators unless the publisher guarantees their stability.

### Donations, declarations and other event records

Prefer a source donor/declarant/person ID. Without one, use an occurrence scoped to the transaction, declaration or source record. Repeated identical names across events remain separate unless corroborating identity evidence exists.

This is less convenient than merging by name, but it prevents a donation, asset or declaration from being assigned to the wrong person.

### Politicians, candidates and office holders

- An MP's parlament.md profile number, or a Wikidata ID, is a source person ID: `dataset.make_id("mp", profile_id)`.
- A candidate on a CEC list is known by name only, so they are scoped to the list: `dataset.make_id("candidate", list_id, name)`. Emit the birth year, occupation and workplace the list gives: they are the evidence that tells two Ion Rusus apart in deduplication (a strongly corroborated candidate, below), never a reason to merge by themselves. A birth year used for matching need not be shown on a site.
- Offices are `Position`s, one per office rather than per term; terms are `Occupancy`s. Their IDs come from the body and the office, not from the holder.
- Write names as the source writes them, with `lang` on the statement where it is known (`ron`, `rus`). English labels for offices and bodies are the sites' job, not the graph's.
- Records kept outside FtM (roll calls, bills, candidacies; see [crawlers' architecture.md](https://github.com/samizdata-co/crawlers/blob/develop/docs/architecture.md#political-data)) name a person or organisation by the ID its crawler emitted, never by a merged `NK-…` ID.

## Sensitive identifiers

National personal numbers, passports, precise birth dates, home addresses and similar values require a separate legal and data-protection decision.

Rules:

- do not use a sensitive identifier directly as a public FtM entity ID;
- do not publish it merely to improve matching;
- do not use an ordinary unsalted hash, which remains vulnerable to enumeration or dictionary attacks;
- do not load it into the published statement store unless publication is explicitly approved;
- if restricted matching is later justified, use access-controlled storage and a keyed construction such as HMAC, with documented key management and migration procedures.

Until restricted matching infrastructure and a lawful basis exist, omit sensitive identifiers rather than improvising a crawler-level solution.

`idschemes` enforces part of this: `make_org_id` refuses a personal scheme such as `MD-IDNP`, and `is_org_id` rejects one. It recognises hashed personal IDs (`MD-IDNP-<hex digest>`) so they can be ranked, but doesn't make them.

## Names

Preserve the source form of every name. Generate normalized forms for search and candidate generation, accounting for:

- Romanian diacritics;
- Cyrillic and Latin scripts;
- transliteration variants;
- surname/given-name ordering;
- initials and patronymics;
- punctuation, whitespace and capitalization.

Normalization must not itself create identity. These are all candidate-generation signals, not merge evidence:

- exact normalized name;
- rare name;
- transliteration equivalence;
- fuzzy string similarity;
- same locality or profession;
- appearing unique in the current database.

Uniqueness in our database only means that another record has not yet been loaded.

# Person identity resolution

## Confidence levels

### A. Deterministic match

A merge can be applied automatically when a verified identifier or explicit source linkage establishes identity.

Examples:

- the same stable official person record referenced by several endpoints;
- an authoritative source explicitly linking an old and new record ID;
- the same lawfully usable personal identifier, if restricted matching has been approved.

### B. Strongly corroborated candidate

Examples:

- exact full name plus the same organisation and specific role over compatible dates;
- name/transliteration match plus matching birth information and career context;
- repeated agreement across several independent sources and attributes.

Initially these remain nomenklatura candidates. They are not automatically merged until a labelled evaluation demonstrates that a documented rule meets the project's required near-zero false-merge tolerance.

### C. Name-based candidate

Exact, normalized, transliterated or fuzzy name matches without strong corroboration. Never merge automatically.

### D. Contradicted match

Evidence indicates separate people. Record a negative resolver judgement where useful so the pair is not repeatedly proposed.

Potential contradictions include incompatible birth information or authoritative identifiers. Different jobs, addresses or simultaneous roles are not necessarily contradictions by themselves.

## Manual review strategy

Reviewing every candidate is neither necessary nor feasible. Prioritize pairs that:

1. affect an automated risk signal;
2. connect a public official to ownership, donations, procurement or enforcement;
3. would combine unusually large or diverse networks;
4. concern a high-traffic profile;
5. can be resolved quickly from authoritative evidence.

Leave low-value ambiguous candidates unresolved. The objective is not a perfectly deduplicated population register.

## Evaluation before any contextual auto-merge

Before enabling an inferred automatic person rule:

1. generate candidate pairs on a representative data release;
2. stratify by name frequency, script/transliteration and available context;
3. manually label a bounded random sample;
4. measure precision and inspect every false merge;
5. document the exact rule, evidence fields and data sources;
6. test the rule against difficult common-name and namesake cases;
7. approve a false-merge tolerance appropriate for public allegations;
8. version the rule and retain a way to reverse its judgements.

Recall is secondary. If a rule cannot achieve the required precision, use it only to rank review candidates.

# Public presentation of unresolved identity

## Search

Search results can group or cross-link records sharing a normalized name, but must state:

> These records have matching names and may describe different people.

Show enough source context to distinguish them: organisation, role, period, locality and dataset.

## Profiles

Do not combine properties and graph edges from unresolved source entities into one ordinary person profile.

Possible alternatives:

- separate profiles with a “possible matching records” section;
- a name index page listing distinct source records;
- dotted or otherwise qualified “possibly the same person” links;
- a review-only cluster view unavailable as an asserted public profile.

A general site disclaimer is insufficient. Uncertainty must appear where the records and relationships are displayed.

## Automated signals

Cross-source signals involving a person require deterministic or explicitly approved identity resolution. A name-only candidate must not turn into claims such as:

- this official owns this company;
- this donor received this contract;
- this declarant omitted this asset.

If unresolved name matches are useful to researchers, expose them as search leads—not risk signals.

# Canonicalization and provenance

Use nomenklatura resolver judgements for cross-source merges and non-matches. The published entity is assembled through `canonical_id`, while statements retain:

- original source entity ID;
- dataset;
- source URL and record ID;
- original values;
- first-seen and last-seen timestamps.

Never rewrite every crawler to emit a chosen canonical hash. Canonical identities can change as evidence improves; source IDs should remain stable.

When several valid IDs exist, prefer the most authoritative structured identifier as the canonical ID. Muckrake already gives org-ids higher canonical weight, making `MD-IDNO-*` the expected canonical ID for registered Moldovan organisations. `idschemes.weight()` sets the full order: org-ids, then hashed personal numbers, Wikidata QIDs, nomenklatura `NK-` IDs, and everything else (dataset hashes, OCIDs, OCD IDs).

# ID recipe changes

Changing an ID recipe can invalidate resolver decisions, create duplicate entities and break public URLs.

Before changing a released recipe:

1. explain why the existing key is unsafe;
2. compare old and new IDs on a full or representative crawl;
3. create deterministic resolver/migration mappings where identity is known;
4. preserve redirects for published profile URLs where practical;
5. update fixtures and exact-ID tests;
6. document the change in the dataset README and release notes.

Do not casually “improve” normalization inside an ID recipe after publication.

# Required tests

Every crawler that emits organisations or people must test:

- exact stability of representative entity and relationship IDs;
- valid `MD-IDNO` normalization without integer coercion;
- malformed official identifier fallback;
- same organisation name with different official IDs remains separate;
- changed organisation name with the same IDNO remains the same entity;
- same person name in different source contexts remains separate;
- exact/transliterated name matches create candidates but not canonical merges;
- every relationship endpoint exists;
- no public ID contains a restricted personal identifier;
- incompatible schemata under one deterministic ID fail loudly;
- resolver application preserves source provenance.

# Summary policy

| Entity/evidence                                           | ID or action                                                   |
| --------------------------------------------------------- | -------------------------------------------------------------- |
| Moldovan organisation with verified IDNO                  | `MD-IDNO-*`; deterministic integration allowed                 |
| Foreign organisation with verified recognized register ID | Corresponding `org-id`; deterministic integration allowed      |
| Organisation with stable source ID                        | Dataset-scoped ID; cross-source resolution remains explicit    |
| Organisation with name only                               | Source/occurrence-scoped ID; name match is only a candidate    |
| Person with verified stable source person ID              | Dataset-scoped person ID                                       |
| Person occurrence without stable person ID                | Context/record-scoped ID                                       |
| Same individual name across records                       | Keep separate; generate a candidate or name index entry        |
| Deterministic person evidence                             | Resolver merge allowed                                         |
| Strong contextual person match                            | Prioritized candidate; initially review rather than auto-merge |
| Fuzzy/transliterated name only                            | Search/candidate signal only                                   |
| Sensitive personal identifier                             | Do not expose or use as public ID                              |

The intended result is not perfect deduplication. It is an evidence-preserving graph in which strong organisation identities integrate automatically, uncertain people remain visibly uncertain, and later resolution can improve the graph without undoing the source record.
