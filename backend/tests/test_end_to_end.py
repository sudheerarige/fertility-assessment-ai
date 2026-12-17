import io
import os
import sys
import tempfile
import pytest
from PIL import Image

# Isolate test DB & reports in temporary directory
TEST_TMP = tempfile.mkdtemp(prefix="fertility_ai_test_")
os.environ["SQLITE_DB_PATH"] = os.path.join(TEST_TMP, "test.db")
os.environ["DATABASE_URL"] = f"sqlite:///{os.environ['SQLITE_DB_PATH']}"

BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BACKEND_DIR)

import config
config.REPORT_DIR = os.path.join(TEST_TMP, "reports")
config.UPLOAD_DIR = os.path.join(TEST_TMP, "uploads")
os.makedirs(config.REPORT_DIR, exist_ok=True)
os.makedirs(config.UPLOAD_DIR, exist_ok=True)

from flask_app import app as flask_app
from database.db import init_db

init_db()


@pytest.fixture()
def client():
    flask_app.config["TESTING"] = True
    with flask_app.test_client() as c:
        yield c


def _register_and_login(client, email, role="clinician"):
    r = client.post("/api/auth/register", json={
        "email": email,
        "full_name": "Dr. Test User",
        "password": "StrongPassword123!",
        "role": role,
        "consent_accepted": True,
        "retention_days": 60,
    })
    assert r.status_code == 200, r.get_json()
    return r.get_json()["access_token"]


def test_health_and_prototype_status(client):
    res = client.get("/api/system/status")
    assert res.status_code == 200
    data = res.get_json()
    assert data["status"] == "healthy"
    assert data["is_prototype"] is True
    assert data["models_trained"] is True
    assert data["cnn_status"]["cnn_available"] is False


def test_auth_consent_and_rbac_isolation(client):
    # Reject registration without consent
    bad = client.post("/api/auth/register", json={
        "email": "noconsent@example.com",
        "full_name": "No Consent",
        "password": "StrongPassword123!",
        "consent_accepted": False,
    })
    assert bad.status_code == 400

    # Protected route requires token
    unauth = client.get("/api/dashboard/summary")
    assert unauth.status_code == 401

    tok_a = _register_and_login(client, "clinician_a@example.com", role="clinician")
    tok_b = _register_and_login(client, "researcher_b@example.com", role="researcher")

    # Clinician A creates female assessment
    res = client.post(
        "/api/assessments/female",
        headers={"Authorization": f"Bearer {tok_a}"},
        json={
            "patient_info": {"full_name": "Jane Doe", "age": 31},
            "clinical_data": {
                "age": 31, "bmi": 23.5, "duration_infertility_years": 1.5,
                "cycle_regularity": "regular", "amh_level": 2.9, "fsh_level": 6.4,
                "lh_level": 5.2, "estradiol_level": 46.0, "follicle_count": 14,
                "pcos": "no", "endometriosis": "no", "diabetes": "no",
                "previous_ivf": "no", "smoking_status": "never",
            },
        },
    )
    assert res.status_code == 200
    aid = res.get_json()["id"]

    # Researcher B cannot access Clinician A's assessment
    forbidden = client.get(f"/api/assessments/{aid}", headers={"Authorization": f"Bearer {tok_b}"})
    assert forbidden.status_code == 403

    # Researcher B sees masked name on their own assessment
    res_b = client.post(
        "/api/assessments/male",
        headers={"Authorization": f"Bearer {tok_b}"},
        json={
            "patient_info": {"full_name": "Alex Mercer", "age": 34},
            "clinical_data": {"male_age": 34, "sperm_count": 32.0, "progressive_motility": 36.0},
        },
    )
    assert res_b.status_code == 200
    data_b = res_b.get_json()
    assert data_b["patient_name"] == "A*** M***"
    assert len(data_b["male_result"]["imputed_fields"]) > 0  # missing fields imputed cleanly


def test_validation_and_couple_with_image_and_pdf(client):
    tok = _register_and_login(client, "couple_doc@example.com", role="clinician")
    headers = {"Authorization": f"Bearer {tok}"}

    # Physiological validation error
    invalid = client.post("/api/assessments/female", headers=headers, json={
        "patient_info": {"full_name": "Invalid Case"},
        "clinical_data": {"age": 30, "amh_level": -1.5},
    })
    assert invalid.status_code == 400
    assert "outside physiological range" in invalid.get_json()["detail"]

    # Reject invalid image extension
    bad_up = client.post(
        "/api/upload/image?image_type=ultrasound",
        headers=headers,
        data={"file": (io.BytesIO(b"not an image"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert bad_up.status_code == 400

    # Upload valid PNG ultrasound phantom
    img_buf = io.BytesIO()
    Image.new("RGB", (200, 200), color=(90, 90, 90)).save(img_buf, format="PNG")
    img_buf.seek(0)
    good_up = client.post(
        "/api/upload/image?image_type=ultrasound",
        headers=headers,
        data={"file": (img_buf, "ovarian_scan.png")},
        content_type="multipart/form-data",
    )
    assert good_up.status_code == 200
    up_data = good_up.get_json()
    assert up_data["preview_analysis"]["cnn_available"] is False

    # Run integrated couple assessment
    cpl = client.post("/api/assessments/couple", headers=headers, json={
        "patient_info": {"full_name": "Couple Test", "age": 30},
        "image_path": up_data["image_path"],
        "image_type": "ultrasound",
        "clinical_data": {
            "age": 30, "bmi": 24.0, "duration_infertility_years": 2.0, "cycle_regularity": "regular",
            "amh_level": 2.6, "fsh_level": 7.1, "lh_level": 5.8, "estradiol_level": 50.0, "follicle_count": 13,
            "pcos": "no", "endometriosis": "no", "diabetes": "no", "previous_ivf": "no", "smoking_status": "never",
            "male_age": 32, "male_bmi": 25.0, "sperm_count": 38.0, "progressive_motility": 35.0,
            "total_motility": 52.0, "sperm_morphology": 5.0, "semen_volume": 2.4,
            "male_diabetes": "no", "male_smoking_status": "never", "previous_reproductive_issues": "no",
            "gender_factor": "combined",
        },
    })
    assert cpl.status_code == 200
    c_data = cpl.get_json()
    assert c_data["female_result"] is not None
    assert c_data["male_result"] is not None
    assert c_data["couple_result"] is not None
    assert c_data["cnn_score"] is None  # Heuristic MUST NOT be fused
    assert c_data["image_analysis"]["gradcam_available"] is False
    assert len(c_data["shap_values"]["contributions"]) == 16
    assert len(c_data["lime_explanation"]["explanation"]) == 8

    # Seed synthetic samples & verify dashboard summary
    seeded = client.post("/api/assessments/seed-samples", headers=headers)
    assert seeded.status_code == 200
    assert len(seeded.get_json()) == 3

    dash = client.get("/api/dashboard/summary", headers=headers)
    assert dash.status_code == 200
    d_json = dash.get_json()
    assert d_json["total_assessments"] == 4
    assert d_json["couple_assessments"] == 2
    assert d_json["female_assessments"] == 1
    assert d_json["male_assessments"] == 1

    # Generate & verify A4 PDF report
    pdf_res = client.get(f"/api/reports/{c_data['id']}/pdf", headers=headers)
    assert pdf_res.status_code == 200
    assert pdf_res.data[:4] == b"%PDF"
    assert len(pdf_res.data) > 10_000

    # Delete retention endpoint
    del_res = client.delete(f"/api/assessments/{c_data['id']}", headers=headers)
    assert del_res.status_code == 200
