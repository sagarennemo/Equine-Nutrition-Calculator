import copy
from dataclasses import asdict

import pytest

from conftest import make_test_hay
from ocr.hay_builder import (
    REQUIRED,
    TYPICAL_MICRONUTRIENTS,
    build_hay_analysis,
    fill_micronutrient_defaults,
)
from ocr.report_parser import KEYWORDS

# The values from hay_analysis.pdf. make_test_hay() in conftest.py was built
# from the same report, so the two should describe the same hay.
PDF_VALUES = {
    "torrsubstans": 66, "energi": 9.2, "smältbart": 60, "kalcium": 2.1,
    "fosfor": 1.6, "magnesium": 1.0, "natrium": 0.2,
    "koppar": 4.0, "zink": 22.7, "mangan": 108.2, "järn": 81.2,
}


def make_checked(**values):
    """A dict shaped like check_nutrients' output. Nutrients not given are missing."""
    checked = {}
    for nutrient in KEYWORDS:
        value = values.get(nutrient)
        checked[nutrient] = {"value": value, "is_normal": value is not None}
    return checked


# --- fill_micronutrient_defaults ---

def test_all_micronutrients_missing_get_typical_values():
    filled = fill_micronutrient_defaults(make_checked(energi=9.2))
    for nutrient, typical in TYPICAL_MICRONUTRIENTS.items():
        assert filled[nutrient] == {"value": typical, "is_normal": True, "defaulted": True}


def test_one_missing_micronutrient_stays_missing():
    # The report has micronutrients, so a missing one is an OCR miss, not a default case
    filled = fill_micronutrient_defaults(make_checked(koppar=11, zink=39, mangan=270))
    assert filled["järn"]["value"] is None
    assert filled["järn"]["defaulted"] is False


def test_found_micronutrients_are_kept():
    filled = fill_micronutrient_defaults(make_checked(**PDF_VALUES))
    for nutrient in TYPICAL_MICRONUTRIENTS:
        assert filled[nutrient]["value"] == PDF_VALUES[nutrient]
        assert filled[nutrient]["defaulted"] is False


def test_other_nutrients_are_not_defaulted():
    filled = fill_micronutrient_defaults(make_checked(energi=9.2))
    assert filled["energi"] == {"value": 9.2, "is_normal": True, "defaulted": False}
    assert filled["magnesium"] == {"value": None, "is_normal": False, "defaulted": False}


def test_input_is_not_changed():
    checked = make_checked(energi=9.2)
    before = copy.deepcopy(checked)
    fill_micronutrient_defaults(checked)
    assert checked == before


# --- build_hay_analysis ---

def test_pdf_values_match_test_hay():
    hay = build_hay_analysis(PDF_VALUES)
    # salt: 0.2 g sodium × 2.54 = 0.508 g, rounded to 0.5 in make_test_hay
    assert asdict(hay) == pytest.approx(asdict(make_test_hay()), abs=0.01)


def test_sodium_is_converted_to_salt():
    hay = build_hay_analysis({**PDF_VALUES, "natrium": 1.0})
    assert hay.salt_g_per_kg_dm == pytest.approx(2.54)


def test_missing_sodium_gives_no_salt():
    hay = build_hay_analysis({**PDF_VALUES, "natrium": None})
    assert hay.salt_g_per_kg_dm == 0


def test_missing_micronutrient_becomes_zero():
    hay = build_hay_analysis({**PDF_VALUES, "koppar": None})
    assert hay.copper_mg_per_kg_dm == 0
    assert hay.zinc_mg_per_kg_dm == pytest.approx(22.7)


def test_selenium_keeps_its_default():
    hay = build_hay_analysis(PDF_VALUES)
    assert hay.selenium_mg_per_kg_dm == 0


@pytest.mark.parametrize("nutrient", REQUIRED)
def test_missing_required_value_raises(nutrient):
    with pytest.raises(ValueError, match=nutrient):
        build_hay_analysis({**PDF_VALUES, nutrient: None})


@pytest.mark.parametrize("nutrient", REQUIRED)
def test_absent_required_key_raises(nutrient):
    # The frontend may only send the fields it has, so a key can be absent entirely
    values = {key: value for key, value in PDF_VALUES.items() if key != nutrient}
    with pytest.raises(ValueError, match=nutrient):
        build_hay_analysis(values)
