import pytest

from ocr.report_parser import match_nutrient


@pytest.mark.parametrize(
    "label, expected",
    [
        ("Smältbart råprotein", "smältbart"),
        ("Omsättbar Energi (OE) - Häst MJ", "energi"),
        ("Magneslum Mg", "magnesium"),   # OCR misread, close enough to match
        ("Kalium K", None),              # lookalike of kalcium, but a different mineral
        ("Råprotein", None),             # lookalike of smältbart råprotein
    ],
)
def test_match_nutrient(label, expected):
    assert match_nutrient(label) == expected


@pytest.mark.parametrize("label", ["Jäm", "JÄRN Fe", "Järn"])
def test_rn_read_as_m_still_matches(label):
    # OCR often reads "rn" as "m": "Järn" → "Jäm"
    assert match_nutrient(label) == "järn"


@pytest.mark.parametrize(
    "label",
    [
        "Kvot smältbart råprotein/omsättbar energi häst",
        "Kvot Ca/P",
        "Krot Smbrp/MJ",   # handwritten "Kvot" as read by OCR
    ],
)
def test_ratio_rows_are_skipped(label):
    assert match_nutrient(label) is None
