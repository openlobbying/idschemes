import pytest

from idschemes import (
    Scheme,
    best_id,
    is_canonical,
    is_nk_id,
    is_ocd_id,
    is_ocid,
    is_personal_id,
    is_qid,
    make_hashed_id,
    make_ocd_division,
    make_ocid,
    normalize_ocd_segment_id,
    normalize_qid,
    parse_ocd_id,
    parse_ocid,
    rank_key,
    scheme_of,
    weight,
)

ORG_ID = "MD-IDNO-1003602023531"
PERSONAL = "MD-IDNP-" + "a" * 64
QID = "Q42"
NK = "NK-6Y3pnBbe9LXNcrsdTmLJAE"
OCID = "ocds-b3wdp1-MD-1772632383919"
OCD = "ocd-division/country:md/raion:ialoveni"
HASHED = make_hashed_id("md-asp", "Ion Rusu")


# Wikidata


@pytest.mark.parametrize("value", ["Q42", "Q1"])
def test_is_qid(value: str):
    assert is_qid(value)


@pytest.mark.parametrize("value", ["q42", "Q", "Q42a", " Q42", "P31", "QX"])
def test_is_not_qid(value: str):
    assert not is_qid(value)


def test_normalize_qid():
    assert normalize_qid("https://www.wikidata.org/wiki/Q42") == "Q42"
    assert normalize_qid(" q42 ") == "Q42"
    assert normalize_qid("Douglas Adams") is None


# nomenklatura


def test_is_nk_id():
    assert is_nk_id(NK)
    assert not is_nk_id("NK-")
    assert not is_nk_id("nk-abc")


# OCIDs


def test_parse_ocid():
    parsed = parse_ocid(OCID)
    assert parsed is not None
    assert parsed.prefix == "ocds-b3wdp1"
    assert parsed.local_id == "MD-1772632383919"
    assert str(parsed) == OCID


@pytest.mark.parametrize(
    "value",
    ["ocds-b3wdp1", "ocds-b3wdp-1", "OCDS-b3wdp1-1", "ocds-B3WDP1-1", "ocds-b3wdp1-a b"],
)
def test_is_not_ocid(value: str):
    assert not is_ocid(value)


def test_make_ocid():
    assert make_ocid("ocds-b3wdp1", "MD-1772632383919") == OCID
    assert make_ocid("b3wdp1", " MD-1772632383919 ") == OCID
    assert make_ocid("b3wdp1", 5) == "ocds-b3wdp1-5"
    assert make_ocid("b3wdp1", "") is None
    assert make_ocid("b3wdp1", None) is None
    assert make_ocid("b3wdp1", "a b") is None
    with pytest.raises(ValueError):
        make_ocid("B3WDP1", "1")
    with pytest.raises(ValueError):
        make_ocid("b3wd", "1")


# OCD IDs


@pytest.mark.parametrize(
    "value",
    [
        "ocd-division/country:md",
        OCD,
        "ocd-division/country:us/state:ny/place:new_york~city",
        "ocd-division/country:md/municipiu:bălți",
        "ocd-jurisdiction/country:us/state:ex/place:example/legislature",
        "ocd-person/ebaff054-05df-11e3-a53b-f0def1bd7298",
        "ocd-organization/ebaff054-05df-11e3-a53b-f0def1bd7298",
        "ocd-bill/ebaff054-05df-11e3-a53b-f0def1bd7298",
    ],
)
def test_is_ocd_id(value: str):
    assert is_ocd_id(value)


@pytest.mark.parametrize(
    "value",
    [
        "ocd-division/state:ny",  # must start with the country
        "ocd-division/country:usa",
        "ocd-division/country:MD",
        "ocd-division/country:md/raion:Ialoveni",
        "ocd-division/country:md/raion:",
        "ocd-division/country:md/raion",
        "ocd-jurisdiction/legislature",
        "ocd-person/not-a-uuid",
        "ocd-division",
        "division/country:md",
    ],
)
def test_is_not_ocd_id(value: str):
    assert not is_ocd_id(value)


def test_parse_ocd_id():
    parsed = parse_ocd_id(OCD)
    assert parsed is not None
    assert parsed.type == "division"
    assert parsed.data == "country:md/raion:ialoveni"
    assert str(parsed) == OCD


def test_make_ocd_division():
    assert make_ocd_division("MD") == "ocd-division/country:md"
    assert make_ocd_division("md", ("raion", "Anenii Noi")) == "ocd-division/country:md/raion:anenii_noi"
    assert (
        make_ocd_division("md", ("municipiu", "Bălți"), ("sector", "Centru"))
        == "ocd-division/country:md/municipiu:bălți/sector:centru"
    )
    assert is_ocd_id(make_ocd_division("md", ("raion", "Ştefan Vodă")))
    with pytest.raises(ValueError):
        make_ocd_division("MDA")
    with pytest.raises(ValueError):
        make_ocd_division("md", ("Raion", "Ialoveni"))
    with pytest.raises(ValueError):
        make_ocd_division("md", ("raion", "  "))


def test_normalize_ocd_segment_id():
    assert normalize_ocd_segment_id("St. Mary's  Parish") == "st._mary~s_parish"


# Personal numbers


def test_is_personal_id():
    assert is_personal_id(PERSONAL)
    assert is_personal_id("MD-IDNP-" + "0" * 40)
    # A raw number is not a hashed ID.
    assert not is_personal_id("MD-IDNP-2003600158029")
    assert not is_personal_id("MD-IDNP-" + "A" * 64)
    assert not is_personal_id("MD-IDNO-" + "a" * 64)


# Schemes and ranking


@pytest.mark.parametrize(
    "identifier, scheme",
    [
        (ORG_ID, Scheme.ORG_ID),
        ("GB-COH-01234567", Scheme.ORG_ID),
        (PERSONAL, Scheme.PERSONAL),
        (QID, Scheme.WIKIDATA),
        (NK, Scheme.NK),
        (OCID, Scheme.OCID),
        (OCD, Scheme.OCD),
        (HASHED, Scheme.OTHER),
        # A raw personal number is no scheme we know, and certainly not an org-id.
        ("MD-IDNP-2003600158029", Scheme.OTHER),
    ],
)
def test_scheme_of(identifier: str, scheme: Scheme):
    assert scheme_of(identifier) == scheme


def test_ranking_order():
    ranked = [ORG_ID, PERSONAL, QID, NK, OCID]
    assert [weight(id) for id in ranked] == sorted((weight(id) for id in ranked), reverse=True)
    assert weight(ORG_ID) > weight(PERSONAL) > weight(QID) > weight(NK) > weight(HASHED)
    assert weight(HASHED) == weight(OCID) == weight(OCD) == 1


def test_weights_match_nomenklatura():
    # nomenklatura's Identifier: 1 for dataset IDs, 2 for NK-, 3 for QIDs.
    assert (weight(HASHED), weight(NK), weight(QID)) == (1, 2, 3)


def test_is_canonical():
    assert is_canonical(ORG_ID)
    assert is_canonical(PERSONAL)
    assert is_canonical(QID)
    assert is_canonical(NK)
    assert not is_canonical(HASHED)
    assert not is_canonical(OCID)


def test_best_id():
    assert best_id([HASHED, NK, QID, ORG_ID, PERSONAL]) == ORG_ID
    assert best_id([HASHED, NK, QID]) == QID
    assert best_id([HASHED, NK]) == NK
    assert best_id([]) is None


def test_rank_key_breaks_ties_by_id():
    assert best_id(["GB-COH-00000001", "GB-COH-00000002"]) == "GB-COH-00000002"
    assert rank_key("a") < rank_key("b")
