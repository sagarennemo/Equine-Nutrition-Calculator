"""End-to-end tests of the OCR pipeline on real hay analysis reports.

OCR is never 100 % reliable, so these tests don't require every value to be
read correctly. They require the pipeline to never be *silently* wrong: each
value is either read correctly or flagged for the user to check.
"""
from functools import cache
from pathlib import Path

import pytest

from ocr.report_parser import extract_nutrients
from ocr.text_extraction import process_all
from ocr.value_checks import check_nutrients

TEST_IMAGES = Path(__file__).parent.parent / "test_images"

NO_MICRONUTRIENTS = {"koppar": None, "zink": None, "mangan": None, "järn": None}

# The true values per kg dry matter from each report.
# None means the report doesn't include that nutrient.
EXPECTED = {
    # AnalyCen photo: per kg feed block, then per kg dry matter block
    "test_hay_analysis1.jpg": {
        "torrsubstans": 84, "smältbart": 57, "energi": 8.9, "kalcium": 2.9,
        "fosfor": 2.4, "magnesium": 1.1, "natrium": None, **NO_MICRONUTRIENTS,
    },
    # Agrilab photo: both columns on the same line
    "test_hay_analysis2.jpg": {
        "torrsubstans": 76, "smältbart": 127, "energi": 9.4, "kalcium": 4.2,
        "fosfor": 2.8, "magnesium": 1.5, "natrium": 0.9, **NO_MICRONUTRIENTS,
    },
    # Eurofins photo: two blocks. Sodium is printed as "<0.5" (below detection limit)
    "test_hay_analysis3.jpg": {
        "torrsubstans": 78, "smältbart": 81, "energi": 11.1, "kalcium": 5.5,
        "fosfor": 2.8, "magnesium": 1.8, "natrium": 0.5, **NO_MICRONUTRIENTS,
    },
    # Eurofins low-resolution scan: minerals only per kg dry matter
    "test_analysis_4.jpg": {
        "torrsubstans": 86.1, "smältbart": 48, "energi": 8.6, "kalcium": 4.7,
        "fosfor": 1.7, "magnesium": 1.7, "natrium": 1.5,
        "koppar": 11, "zink": 39, "mangan": 270, "järn": 70,
    },
    # Vidilab PDF with a text layer (no OCR)
    "hay_analysis.pdf": {
        "torrsubstans": 66, "smältbart": 60, "energi": 9.2, "kalcium": 2.1,
        "fosfor": 1.6, "magnesium": 1.0, "natrium": 0.2,
        "koppar": 4.0, "zink": 22.7, "mangan": 108.2, "järn": 81.2,
    },
}

# How many values each report currently reads correctly. 
MIN_CORRECTLY_READ = {
    "test_hay_analysis1.jpg": 6,   # all 6 on the report
    "test_hay_analysis2.jpg": 5,   # energy (92.4) and magnesium (1.2) misread, both flagged
    # All 7 with Tesseract 5.5 (macOS); the older Tesseract on Ubuntu (CI) misses
    # the energy value. It is still flagged, which the test above checks.
    "test_hay_analysis3.jpg": 6,
    "test_analysis_4.jpg": 10,     # Tesseract skips the magnesium row
    "hay_analysis.pdf": 11,        # all 11
}

# Values read correctly but still flagged, and why.
KNOWN_FALSE_ALARMS = {
    ("test_hay_analysis3.jpg", "natrium"):
        "printed as '<0.5' and only in the dry matter block, so it has one number "
        "on a two-column report",
}


@cache
def run_pipeline(report):
    """OCR, parse and check a report once; the tests below share the result."""
    result = process_all([str(TEST_IMAGES / report)])[0]
    assert "error" not in result, f"{report} could not be processed: {result.get('error')}"
    return check_nutrients(extract_nutrients(result["text"]))


def matches(value, expected):
    if value is None or expected is None:
        return value is expected
    return value == pytest.approx(expected)


@pytest.mark.parametrize("report", EXPECTED)
def test_values_are_correct_or_flagged(report):
    checked = run_pipeline(report)
    silently_wrong = {}
    for nutrient, expected in EXPECTED[report].items():
        result = checked[nutrient]
        if not matches(result["value"], expected) and result["is_normal"]:
            silently_wrong[nutrient] = f"read {result['value']}, report says {expected}"
    assert not silently_wrong, f"wrong values that were not flagged: {silently_wrong}"


@pytest.mark.parametrize("report", EXPECTED)
def test_correct_values_are_not_flagged(report):
    checked = run_pipeline(report)
    false_alarms = []
    for nutrient, expected in EXPECTED[report].items():
        result = checked[nutrient]
        read_correctly = expected is not None and matches(result["value"], expected)
        if read_correctly and not result["is_normal"] and (report, nutrient) not in KNOWN_FALSE_ALARMS:
            false_alarms.append(nutrient)
    assert not false_alarms, f"correct values that were flagged: {false_alarms}"


@pytest.mark.parametrize("report", EXPECTED)
def test_reads_at_least_as_many_values_as_before(report):
    checked = run_pipeline(report)
    correct = [
        nutrient for nutrient, expected in EXPECTED[report].items()
        if expected is not None and matches(checked[nutrient]["value"], expected)
    ]
    assert len(correct) >= MIN_CORRECTLY_READ[report], (
        f"only {len(correct)} values read correctly, expected at least "
        f"{MIN_CORRECTLY_READ[report]}: {correct}"
    )
