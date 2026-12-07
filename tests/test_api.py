from pathlib import Path

from fastapi.testclient import TestClient

from api import app

client = TestClient(app)

# The values from hay_analysis.pdf, as the frontend would send them after confirming
PDF_HAY = {
    "torrsubstans": 66, "energi": 9.2, "smältbart": 60, "kalcium": 2.1,
    "fosfor": 1.6, "magnesium": 1.0, "natrium": 0.2,
    "koppar": 4.0, "zink": 22.7, "mangan": 108.2, "järn": 81.2,
}

TEST_IMAGES = Path(__file__).parent.parent / "test_images"


def make_request(**changes):
    """A valid /ration request body; pass keyword arguments to change fields."""
    body = {
        "current_weight": 500,
        "ideal_weight": 500,
        "keeper_type": "normal_keeper",
        "is_stallion": False,
        "workload_level": "light",
        "no_grain": False,
        "meals": 2,
        "hay": PDF_HAY,
    }
    body.update(changes)
    return body


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_ration_returns_a_ration():
    response = client.post("/ration", json=make_request())
    assert response.status_code == 200
    result = response.json()
    assert result["hay_kg"] > 0
    assert "energy_mj_per_kg_dm" in result["nutrient_coverage"]


def test_ration_with_advanced_workload():
    body = make_request(
        workload_level="advanced",
        advanced_workload={"walk_minutes": 30, "trot_canter_minutes": 20, "days_per_week": 3},
    )
    response = client.post("/ration", json=body)
    assert response.status_code == 200


def test_advanced_workload_without_details_is_rejected():
    response = client.post("/ration", json=make_request(workload_level="advanced"))
    assert response.status_code == 422


def test_missing_required_hay_value_is_rejected():
    response = client.post("/ration", json=make_request(hay={**PDF_HAY, "magnesium": None}))
    assert response.status_code == 422
    assert "magnesium" in response.json()["detail"]


def test_invalid_weight_is_rejected():
    # Checked by the Field(gt=0) rule in RationRequest, before the endpoint runs
    response = client.post("/ration", json=make_request(current_weight=-10))
    assert response.status_code == 422


def test_unknown_keeper_type_is_rejected():
    response = client.post("/ration", json=make_request(keeper_type="lazy_keeper"))
    assert response.status_code == 422


def test_workload_levels():
    response = client.get("/workload-levels")
    assert response.status_code == 200
    assert response.json()["light"] == 25


def test_hay_analysis_reads_one_file():
    with open(TEST_IMAGES / "hay_analysis.pdf", "rb") as report:
        response = client.post("/hay-analysis", files={"files": report})
    assert response.status_code == 200
    assert response.json()["energi"]["value"] == 9.2


def test_hay_analysis_rejects_wrong_file_type():
    fake = ("notes.txt", b"hello", "text/plain")
    response = client.post("/hay-analysis", files={"files": fake})
    assert response.status_code == 422
    assert "notes.txt" in response.json()["detail"]


def test_hay_analysis_rejects_too_many_files():
    pages = [("files", (f"page{n}.jpg", b"x", "image/jpeg")) for n in range(6)]
    response = client.post("/hay-analysis", files=pages)
    assert response.status_code == 422

def test_hay_analysis_multiple_pages():
    with open(TEST_IMAGES / "hay_analysis_page_2.jpg", "rb") as first, open(TEST_IMAGES / "hay_analysis_page_3.jpg",  "rb") as second:
        response = client.post("/hay-analysis", files = [("files", first), ("files", second)])
        assert response.status_code == 200
        assert response.json()["energi"]["value"] == 9.2 # from first page
        assert response.json()["kalcium"]["value"] == 2.1 # from second page
        # OCR reads "Järn" as "Jäm"; the parser treats "rn" and "m" as the same
        assert response.json()["järn"]["value"] == 81.2
        # The "Kvot smältbart råprotein/..." ratio row must not be read as protein
        assert response.json()["smältbart"] == {"value": 60.0, "is_normal": True, "defaulted": False}
        # "Fosfor 1.6" is misread as "Föstor 1.5": better missing than silently wrong
        assert response.json()["fosfor"]["value"] is None


