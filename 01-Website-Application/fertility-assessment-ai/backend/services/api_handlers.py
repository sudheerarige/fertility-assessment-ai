"""
Shared HTTP-agnostic request handlers for Fertility Assessment AI.
Consumed by both FastAPI (`app.py`) and Flask (`flask_app.py`) so all validation,
RBAC, file-upload checks, ML inference, and privacy rules stay in a single source of truth.
"""
import io
import os
import sys
import uuid
from typing import Optional
from PIL import Image

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from auth import security
from database import db
from models import clinical_predictor, image_model
from services import assessment_service, pdf_report


class ApiError(Exception):
    def __init__(self, status_code: int, detail: str):
        super().__init__(detail)
        self.status_code = status_code
        self.detail = detail


def authenticate_header(auth_header: Optional[str]) -> dict:
    token = security.extract_bearer_token(auth_header)
    if not token:
        raise ApiError(401, "Authentication required. Provide a valid Bearer token.")
    payload = security.decode_access_token(token)
    if not payload:
        raise ApiError(401, "Invalid or expired authentication token.")
    user = db.get_user_by_id(payload["user_id"])
    if not user:
        raise ApiError(401, "User account no longer exists.")
    return user


def handle_system_status() -> dict:
    manifest = clinical_predictor.get_model_manifest()
    cnn = image_model.get_cnn_status()
    return {
        "status": "healthy",
        "database_backend": "sqlalchemy" if db.HAS_SQLALCHEMY else "sqlite3",
        "prototype_notice": manifest.get("training_data_notice"),
        "is_prototype": manifest.get("is_prototype", True),
        "models_trained": manifest.get("models_trained", False),
        "xgboost_installed": manifest.get("xgboost_installed", False),
        "scopes": manifest.get("scopes", {}),
        "cnn_status": cnn,
    }


def handle_register(body: dict) -> dict:
    email = (body.get("email") or "").strip().lower()
    full_name = (body.get("full_name") or "").strip()
    password = body.get("password") or ""
    role = (body.get("role") or "clinician").strip().lower()
    consent = bool(body.get("consent_accepted", False))
    retention_days = int(body.get("retention_days") or config.DEFAULT_RETENTION_DAYS)

    if not email or "@" not in email:
        raise ApiError(400, "A valid email address is required.")
    if not full_name:
        raise ApiError(400, "Full name is required.")
    if role not in security.VALID_ROLES:
        raise ApiError(400, f"Role must be one of {sorted(security.VALID_ROLES)}.")
    if not consent:
        raise ApiError(400, "Privacy & prototype research consent must be accepted to register.")
    if db.get_user_by_email(email):
        raise ApiError(409, "An account with this email already exists.")

    try:
        pw_hash = security.hash_password(password)
    except ValueError as exc:
        raise ApiError(400, str(exc))

    user = db.create_user(email, full_name, role, pw_hash, consent, retention_days)
    db.log_audit(user["id"], "REGISTER", "user", user["id"], f"role={role}")
    token = security.create_access_token(user["id"], user["email"], user["role"], user["full_name"])
    return {"access_token": token, "token_type": "bearer", "user": _safe_user(user)}


def handle_login(body: dict) -> dict:
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""
    user = db.get_user_by_email(email)
    if not user or not security.verify_password(password, user["password_hash"]):
        raise ApiError(401, "Invalid email or password.")
    db.log_audit(user["id"], "LOGIN", "user", user["id"], None)
    token = security.create_access_token(user["id"], user["email"], user["role"], user["full_name"])
    return {"access_token": token, "token_type": "bearer", "user": _safe_user(user)}


def _safe_user(user: dict) -> dict:
    return {
        "id": user["id"],
        "email": user["email"],
        "full_name": user["full_name"],
        "role": user["role"],
        "consent_accepted": user["consent_accepted"],
        "consent_timestamp": user["consent_timestamp"],
        "retention_days": user["retention_days"],
        "created_at": user["created_at"],
    }


def handle_update_privacy(user: dict, body: dict) -> dict:
    consent = bool(body.get("consent_accepted", user["consent_accepted"]))
    retention = int(body.get("retention_days") or user["retention_days"])
    if retention < 1 or retention > 3650:
        raise ApiError(400, "Retention days must be between 1 and 3650.")
    updated = db.update_user_privacy(user["id"], consent, retention)
    db.log_audit(user["id"], "UPDATE_PRIVACY", "user", user["id"], f"retention={retention}")
    return _safe_user(updated)


def handle_upload_image(user: dict, image_type: str, filename: str, file_bytes: bytes) -> dict:
    image_type = (image_type or "").strip().lower()
    if image_type not in config.ALLOWED_IMAGE_TYPES:
        raise ApiError(400, f"image_type must be one of {sorted(config.ALLOWED_IMAGE_TYPES)}.")
    if not filename:
        raise ApiError(400, "Uploaded file must have a valid filename.")
    ext = os.path.splitext(filename)[1].lower()
    if ext not in config.ALLOWED_IMAGE_EXTENSIONS:
        raise ApiError(400, f"Unsupported file extension '{ext}'. Allowed: {sorted(config.ALLOWED_IMAGE_EXTENSIONS)}.")
    if len(file_bytes) == 0:
        raise ApiError(400, "Uploaded image file is empty.")
    if len(file_bytes) > config.MAX_UPLOAD_BYTES:
        raise ApiError(413, f"File exceeds maximum size limit ({config.MAX_UPLOAD_BYTES // (1024*1024)} MB).")

    # Verify actual image headers/payload with Pillow
    try:
        with Image.open(io.BytesIO(file_bytes)) as img:
            img.verify()
    except Exception:
        raise ApiError(400, "Uploaded file is not a valid image or has corrupted bytes.")

    unique_name = f"{image_type}_{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(config.UPLOAD_DIR, unique_name)
    with open(save_path, "wb") as f:
        f.write(file_bytes)

    analysis = image_model.analyze_image(save_path, image_type)
    db.log_audit(user["id"], "UPLOAD_IMAGE", "upload", None, f"type={image_type},file={unique_name}")
    return {
        "image_path": save_path,
        "filename": unique_name,
        "image_type": image_type,
        "preview_analysis": analysis,
    }


def _check_access(user: dict, owner_user_id: int):
    if user["role"] != "admin" and owner_user_id != user["id"]:
        raise ApiError(403, "Access denied: you do not have permission to access this record.")


def handle_create_patient(user: dict, body: dict) -> dict:
    full_name = (body.get("full_name") or "").strip()
    if not full_name:
        raise ApiError(400, "Patient full_name is required.")
    age = body.get("age")
    age_int = int(age) if age not in (None, "") else None
    sex_profile = body.get("sex_profile") or "couple"
    clinical_data = body.get("clinical_data") or {}
    consent_given = bool(body.get("consent_given", True))
    p = db.create_patient(user["id"], full_name, age_int, sex_profile, clinical_data, consent_given)
    db.log_audit(user["id"], "CREATE_PATIENT", "patient", p["id"], None)
    return _mask_patient_for_role(p, user["role"])


def _mask_patient_for_role(patient: dict, role: str) -> dict:
    p = dict(patient)
    p["full_name"] = security.mask_patient_name(p["full_name"], role)
    return p


def _mask_assessment_for_role(assessment: dict, role: str) -> dict:
    a = dict(assessment)
    if a.get("patient_name"):
        a["patient_name"] = security.mask_patient_name(a["patient_name"], role)
    return a


def handle_list_patients(user: dict) -> list:
    items = db.list_patients(user["id"], user["role"])
    return [_mask_patient_for_role(p, user["role"]) for p in items]


def handle_delete_patient(user: dict, patient_id: int) -> dict:
    p = db.get_patient(patient_id)
    if not p:
        raise ApiError(404, "Patient not found.")
    _check_access(user, p["owner_user_id"])
    db.delete_patient(patient_id)
    db.log_audit(user["id"], "DELETE_PATIENT", "patient", patient_id, None)
    return {"deleted": True, "patient_id": patient_id}


def handle_run_assessment(user: dict, assessment_type: str, body: dict) -> dict:
    try:
        saved = assessment_service.run_assessment(
            owner_user_id=user["id"],
            assessment_type=assessment_type,
            patient_id=body.get("patient_id"),
            patient_info=body.get("patient_info"),
            payload=body.get("clinical_data") or body,
            image_path=body.get("image_path"),
            image_type=body.get("image_type"),
        )
        return _mask_assessment_for_role(saved, user["role"])
    except LookupError as exc:
        raise ApiError(404, str(exc))
    except ValueError as exc:
        raise ApiError(400, str(exc))


def handle_list_assessments(user: dict, assessment_type: Optional[str] = None, search: Optional[str] = None) -> list:
    rows = db.list_assessments(user["id"], user["role"], assessment_type, search)
    return [_mask_assessment_for_role(r, user["role"]) for r in rows]


def handle_get_assessment(user: dict, assessment_id: int) -> dict:
    a = db.get_assessment(assessment_id)
    if not a:
        raise ApiError(404, "Assessment not found.")
    _check_access(user, a["owner_user_id"])
    return _mask_assessment_for_role(a, user["role"])


def handle_delete_assessment(user: dict, assessment_id: int) -> dict:
    a = db.get_assessment(assessment_id)
    if not a:
        raise ApiError(404, "Assessment not found.")
    _check_access(user, a["owner_user_id"])
    db.delete_assessment(assessment_id)
    db.log_audit(user["id"], "DELETE_ASSESSMENT", "assessment", assessment_id, None)
    return {"deleted": True, "assessment_id": assessment_id}


def handle_seed_samples(user: dict) -> list:
    created = assessment_service.seed_synthetic_samples(user["id"])
    return [_mask_assessment_for_role(r, user["role"]) for r in created]


def handle_dashboard_summary(user: dict) -> dict:
    assessments = db.list_assessments(user["id"], user["role"])
    patients = db.list_patients(user["id"], user["role"])
    female_count = sum(1 for a in assessments if a["assessment_type"] == "female")
    male_count = sum(1 for a in assessments if a["assessment_type"] == "male")
    couple_count = sum(1 for a in assessments if a["assessment_type"] == "couple")

    buckets = [
        {"bucket": "0-20%", "count": sum(1 for a in assessments if a["fused_score"] < 0.2)},
        {"bucket": "20-40%", "count": sum(1 for a in assessments if 0.2 <= a["fused_score"] < 0.4)},
        {"bucket": "40-60%", "count": sum(1 for a in assessments if 0.4 <= a["fused_score"] < 0.6)},
        {"bucket": "60-80%", "count": sum(1 for a in assessments if 0.6 <= a["fused_score"] < 0.8)},
        {"bucket": "80-100%", "count": sum(1 for a in assessments if a["fused_score"] >= 0.8)},
    ]

    risk_breakdown = {
        "Low Subfertility Risk Indicators": sum(1 for a in assessments if "Low" in a["risk_category"]),
        "Moderate / Borderline Risk Indicators": sum(1 for a in assessments if "Moderate" in a["risk_category"]),
        "Elevated Subfertility Risk Indicators": sum(1 for a in assessments if "Elevated" in a["risk_category"]),
    }

    avg_score = round(sum(a["fused_score"] for a in assessments) / len(assessments), 4) if assessments else 0.0
    masked_recent = [_mask_assessment_for_role(a, user["role"]) for a in assessments[:8]]

    return {
        "total_patients": len(patients),
        "total_assessments": len(assessments),
        "female_assessments": female_count,
        "male_assessments": male_count,
        "couple_assessments": couple_count,
        "average_fused_score": avg_score,
        "risk_distribution": buckets,
        "risk_breakdown": risk_breakdown,
        "recent_assessments": masked_recent,
        "system_status": handle_system_status(),
    }


def handle_generate_pdf(user: dict, assessment_id: int) -> str:
    a = db.get_assessment(assessment_id)
    if not a:
        raise ApiError(404, "Assessment not found.")
    _check_access(user, a["owner_user_id"])
    masked = _mask_assessment_for_role(a, user["role"])
    path = pdf_report.generate_pdf_report(masked)
    db.update_assessment_report_path(assessment_id, path)
    db.log_audit(user["id"], "DOWNLOAD_PDF", "assessment", assessment_id, None)
    return path
