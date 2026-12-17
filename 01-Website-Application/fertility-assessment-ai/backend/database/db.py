"""
Database Persistence Layer for Fertility Assessment AI.

Uses SQLAlchemy (supporting both SQLite local dev and MySQL production via DATABASE_URL)
when SQLAlchemy is installed, and transparently falls back to Python's standard-library
sqlite3 module with identical tables and methods when SQLAlchemy is not present.
"""
import datetime
import json
import os
import sqlite3
import sys
import uuid
from typing import Optional

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

try:
    from sqlalchemy import (
        Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text, create_engine
    )
    from sqlalchemy.orm import declarative_base, sessionmaker
    HAS_SQLALCHEMY = True
except ImportError:
    HAS_SQLALCHEMY = False


def _utc_now_iso() -> str:
    return datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


if HAS_SQLALCHEMY:
    _connect_args = {"check_same_thread": False} if config.DATABASE_URL.startswith("sqlite") else {}
    engine = create_engine(config.DATABASE_URL, connect_args=_connect_args)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()

    class UserModel(Base):
        __tablename__ = "users"
        id = Column(Integer, primary_key=True, index=True)
        email = Column(String(255), unique=True, nullable=False, index=True)
        full_name = Column(String(255), nullable=False)
        role = Column(String(50), nullable=False, default="clinician")
        password_hash = Column(String(512), nullable=False)
        consent_accepted = Column(Boolean, nullable=False, default=False)
        consent_timestamp = Column(DateTime, nullable=True)
        retention_days = Column(Integer, nullable=False, default=config.DEFAULT_RETENTION_DAYS)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)

    class PatientModel(Base):
        __tablename__ = "patients"
        id = Column(Integer, primary_key=True, index=True)
        owner_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        patient_code = Column(String(64), nullable=False)
        full_name = Column(String(255), nullable=False)
        age = Column(Integer, nullable=True)
        sex_profile = Column(String(32), nullable=False, default="couple")
        clinical_data_json = Column(Text, nullable=False)
        consent_given = Column(Boolean, nullable=False, default=True)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)

    class AssessmentModel(Base):
        __tablename__ = "assessments"
        id = Column(Integer, primary_key=True, index=True)
        patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
        owner_user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
        assessment_type = Column(String(32), nullable=False)
        input_payload_json = Column(Text, nullable=False)
        female_result_json = Column(Text, nullable=True)
        male_result_json = Column(Text, nullable=True)
        couple_result_json = Column(Text, nullable=True)
        rf_score = Column(Float, nullable=True)
        secondary_score = Column(Float, nullable=True)
        secondary_model_name = Column(String(120), nullable=True)
        cnn_score = Column(Float, nullable=True)
        fused_score = Column(Float, nullable=False)
        risk_category = Column(String(64), nullable=False)
        uncertainty_json = Column(Text, nullable=True)
        shap_json = Column(Text, nullable=True)
        lime_json = Column(Text, nullable=True)
        image_path = Column(String(500), nullable=True)
        image_type = Column(String(32), nullable=True)
        image_analysis_json = Column(Text, nullable=True)
        gradcam_path = Column(String(500), nullable=True)
        report_path = Column(String(500), nullable=True)
        is_prototype_synthetic = Column(Boolean, nullable=False, default=True)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)

    class AuditLogModel(Base):
        __tablename__ = "audit_logs"
        id = Column(Integer, primary_key=True, index=True)
        user_id = Column(Integer, nullable=True)
        action = Column(String(120), nullable=False)
        resource_type = Column(String(64), nullable=False)
        resource_id = Column(Integer, nullable=True)
        details = Column(String(500), nullable=True)
        created_at = Column(DateTime, default=datetime.datetime.utcnow)


def _sqlite_conn():
    conn = sqlite3.connect(config.SQLITE_DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    """Initialize relational tables for SQLAlchemy (SQLite/MySQL) or sqlite3 fallback."""
    if HAS_SQLALCHEMY:
        Base.metadata.create_all(bind=engine)
        return
    with _sqlite_conn() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'clinician',
                password_hash TEXT NOT NULL,
                consent_accepted INTEGER NOT NULL DEFAULT 0,
                consent_timestamp TEXT NULL,
                retention_days INTEGER NOT NULL DEFAULT 90,
                created_at TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_user_id INTEGER NOT NULL,
                patient_code TEXT NOT NULL,
                full_name TEXT NOT NULL,
                age INTEGER NULL,
                sex_profile TEXT NOT NULL DEFAULT 'couple',
                clinical_data_json TEXT NOT NULL,
                consent_given INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS assessments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_id INTEGER NOT NULL,
                owner_user_id INTEGER NOT NULL,
                assessment_type TEXT NOT NULL,
                input_payload_json TEXT NOT NULL,
                female_result_json TEXT NULL,
                male_result_json TEXT NULL,
                couple_result_json TEXT NULL,
                rf_score REAL NULL,
                secondary_score REAL NULL,
                secondary_model_name TEXT NULL,
                cnn_score REAL NULL,
                fused_score REAL NOT NULL,
                risk_category TEXT NOT NULL,
                uncertainty_json TEXT NULL,
                shap_json TEXT NULL,
                lime_json TEXT NULL,
                image_path TEXT NULL,
                image_type TEXT NULL,
                image_analysis_json TEXT NULL,
                gradcam_path TEXT NULL,
                report_path TEXT NULL,
                is_prototype_synthetic INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                FOREIGN KEY (owner_user_id) REFERENCES users(id) ON DELETE CASCADE
            );
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NULL,
                action TEXT NOT NULL,
                resource_type TEXT NOT NULL,
                resource_id INTEGER NULL,
                details TEXT NULL,
                created_at TEXT NOT NULL
            );
            """
        )


def _row_to_user(row) -> Optional[dict]:
    if row is None:
        return None
    if isinstance(row, sqlite3.Row):
        d = dict(row)
        d["consent_accepted"] = bool(d["consent_accepted"])
        return d
    return {
        "id": row.id,
        "email": row.email,
        "full_name": row.full_name,
        "role": row.role,
        "password_hash": row.password_hash,
        "consent_accepted": bool(row.consent_accepted),
        "consent_timestamp": row.consent_timestamp.isoformat() + "Z" if row.consent_timestamp else None,
        "retention_days": row.retention_days,
        "created_at": row.created_at.isoformat() + "Z" if row.created_at else None,
    }


def create_user(email: str, full_name: str, role: str, password_hash: str,
                consent_accepted: bool, retention_days: int = 90) -> dict:
    now_iso = _utc_now_iso()
    email_norm = email.strip().lower()
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            now_dt = datetime.datetime.utcnow()
            u = UserModel(
                email=email_norm,
                full_name=full_name.strip(),
                role=role,
                password_hash=password_hash,
                consent_accepted=consent_accepted,
                consent_timestamp=now_dt if consent_accepted else None,
                retention_days=retention_days,
                created_at=now_dt,
            )
            db.add(u)
            db.commit()
            db.refresh(u)
            return _row_to_user(u)
    with _sqlite_conn() as conn:
        cur = conn.execute(
            """INSERT INTO users (email, full_name, role, password_hash, consent_accepted, consent_timestamp, retention_days, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (email_norm, full_name.strip(), role, password_hash, int(consent_accepted),
             now_iso if consent_accepted else None, retention_days, now_iso),
        )
        row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return _row_to_user(row)


def get_user_by_email(email: str) -> Optional[dict]:
    email_norm = email.strip().lower()
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            return _row_to_user(db.query(UserModel).filter(UserModel.email == email_norm).first())
    with _sqlite_conn() as conn:
        return _row_to_user(conn.execute("SELECT * FROM users WHERE email = ?", (email_norm,)).fetchone())


def get_user_by_id(user_id: int) -> Optional[dict]:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            return _row_to_user(db.query(UserModel).filter(UserModel.id == user_id).first())
    with _sqlite_conn() as conn:
        return _row_to_user(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


def update_user_privacy(user_id: int, consent_accepted: bool, retention_days: int) -> Optional[dict]:
    now_iso = _utc_now_iso()
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            u = db.query(UserModel).filter(UserModel.id == user_id).first()
            if not u:
                return None
            u.consent_accepted = consent_accepted
            if consent_accepted and not u.consent_timestamp:
                u.consent_timestamp = datetime.datetime.utcnow()
            u.retention_days = retention_days
            db.commit()
            db.refresh(u)
            return _row_to_user(u)
    with _sqlite_conn() as conn:
        conn.execute(
            "UPDATE users SET consent_accepted = ?, consent_timestamp = COALESCE(consent_timestamp, ?), retention_days = ? WHERE id = ?",
            (int(consent_accepted), now_iso if consent_accepted else None, retention_days, user_id),
        )
        return _row_to_user(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


def _row_to_patient(row) -> Optional[dict]:
    if row is None:
        return None
    if isinstance(row, sqlite3.Row):
        d = dict(row)
        d["clinical_data"] = json.loads(d.pop("clinical_data_json") or "{}")
        d["consent_given"] = bool(d["consent_given"])
        return d
    return {
        "id": row.id,
        "owner_user_id": row.owner_user_id,
        "patient_code": row.patient_code,
        "full_name": row.full_name,
        "age": row.age,
        "sex_profile": row.sex_profile,
        "clinical_data": json.loads(row.clinical_data_json or "{}"),
        "consent_given": bool(row.consent_given),
        "created_at": row.created_at.isoformat() + "Z" if row.created_at else None,
    }


def create_patient(owner_user_id: int, full_name: str, age: Optional[int],
                   sex_profile: str, clinical_data: dict, consent_given: bool = True) -> dict:
    patient_code = f"PT-{uuid.uuid4().hex[:8].upper()}"
    now_iso = _utc_now_iso()
    raw_json = json.dumps(clinical_data)
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            p = PatientModel(
                owner_user_id=owner_user_id,
                patient_code=patient_code,
                full_name=full_name.strip(),
                age=age,
                sex_profile=sex_profile,
                clinical_data_json=raw_json,
                consent_given=consent_given,
            )
            db.add(p)
            db.commit()
            db.refresh(p)
            return _row_to_patient(p)
    with _sqlite_conn() as conn:
        cur = conn.execute(
            """INSERT INTO patients (owner_user_id, patient_code, full_name, age, sex_profile, clinical_data_json, consent_given, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (owner_user_id, patient_code, full_name.strip(), age, sex_profile, raw_json, int(consent_given), now_iso),
        )
        return _row_to_patient(conn.execute("SELECT * FROM patients WHERE id = ?", (cur.lastrowid,)).fetchone())


def list_patients(owner_user_id: int, role: str) -> list:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            q = db.query(PatientModel)
            if role != "admin":
                q = q.filter(PatientModel.owner_user_id == owner_user_id)
            return [_row_to_patient(r) for r in q.order_by(PatientModel.id.desc()).all()]
    with _sqlite_conn() as conn:
        if role == "admin":
            rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
        else:
            rows = conn.execute("SELECT * FROM patients WHERE owner_user_id = ? ORDER BY id DESC", (owner_user_id,)).fetchall()
        return [_row_to_patient(r) for r in rows]


def get_patient(patient_id: int) -> Optional[dict]:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            return _row_to_patient(db.query(PatientModel).filter(PatientModel.id == patient_id).first())
    with _sqlite_conn() as conn:
        return _row_to_patient(conn.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone())


def delete_patient(patient_id: int) -> bool:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            p = db.query(PatientModel).filter(PatientModel.id == patient_id).first()
            if not p:
                return False
            db.query(AssessmentModel).filter(AssessmentModel.patient_id == patient_id).delete()
            db.delete(p)
            db.commit()
            return True
    with _sqlite_conn() as conn:
        cur = conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
        return cur.rowcount > 0


def _row_to_assessment(row, patient_name: Optional[str] = None, patient_code: Optional[str] = None) -> Optional[dict]:
    if row is None:
        return None
    if isinstance(row, sqlite3.Row):
        d = dict(row)
        return {
            "id": d["id"],
            "patient_id": d["patient_id"],
            "owner_user_id": d["owner_user_id"],
            "patient_name": d.get("patient_name") or patient_name,
            "patient_code": d.get("patient_code") or patient_code,
            "assessment_type": d["assessment_type"],
            "input_payload": json.loads(d["input_payload_json"] or "{}"),
            "female_result": json.loads(d["female_result_json"]) if d["female_result_json"] else None,
            "male_result": json.loads(d["male_result_json"]) if d["male_result_json"] else None,
            "couple_result": json.loads(d["couple_result_json"]) if d["couple_result_json"] else None,
            "rf_score": d["rf_score"],
            "secondary_score": d["secondary_score"],
            "secondary_model_name": d["secondary_model_name"],
            "cnn_score": d["cnn_score"],
            "fused_score": d["fused_score"],
            "risk_category": d["risk_category"],
            "uncertainty": json.loads(d["uncertainty_json"]) if d["uncertainty_json"] else {},
            "shap_values": json.loads(d["shap_json"]) if d["shap_json"] else {},
            "lime_explanation": json.loads(d["lime_json"]) if d["lime_json"] else {},
            "image_path": d["image_path"],
            "image_type": d["image_type"],
            "image_analysis": json.loads(d["image_analysis_json"]) if d["image_analysis_json"] else None,
            "gradcam_path": d["gradcam_path"],
            "report_path": d["report_path"],
            "is_prototype_synthetic": bool(d["is_prototype_synthetic"]),
            "created_at": d["created_at"],
        }
    return {
        "id": row.id,
        "patient_id": row.patient_id,
        "owner_user_id": row.owner_user_id,
        "patient_name": patient_name,
        "patient_code": patient_code,
        "assessment_type": row.assessment_type,
        "input_payload": json.loads(row.input_payload_json or "{}"),
        "female_result": json.loads(row.female_result_json) if row.female_result_json else None,
        "male_result": json.loads(row.male_result_json) if row.male_result_json else None,
        "couple_result": json.loads(row.couple_result_json) if row.couple_result_json else None,
        "rf_score": row.rf_score,
        "secondary_score": row.secondary_score,
        "secondary_model_name": row.secondary_model_name,
        "cnn_score": row.cnn_score,
        "fused_score": row.fused_score,
        "risk_category": row.risk_category,
        "uncertainty": json.loads(row.uncertainty_json) if row.uncertainty_json else {},
        "shap_values": json.loads(row.shap_json) if row.shap_json else {},
        "lime_explanation": json.loads(row.lime_json) if row.lime_json else {},
        "image_path": row.image_path,
        "image_type": row.image_type,
        "image_analysis": json.loads(row.image_analysis_json) if row.image_analysis_json else None,
        "gradcam_path": row.gradcam_path,
        "report_path": row.report_path,
        "is_prototype_synthetic": bool(row.is_prototype_synthetic),
        "created_at": row.created_at.isoformat() + "Z" if row.created_at else None,
    }


def create_assessment(data: dict) -> dict:
    now_iso = _utc_now_iso()
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            a = AssessmentModel(
                patient_id=data["patient_id"],
                owner_user_id=data["owner_user_id"],
                assessment_type=data["assessment_type"],
                input_payload_json=json.dumps(data["input_payload"]),
                female_result_json=json.dumps(data["female_result"]) if data.get("female_result") else None,
                male_result_json=json.dumps(data["male_result"]) if data.get("male_result") else None,
                couple_result_json=json.dumps(data["couple_result"]) if data.get("couple_result") else None,
                rf_score=data.get("rf_score"),
                secondary_score=data.get("secondary_score"),
                secondary_model_name=data.get("secondary_model_name"),
                cnn_score=data.get("cnn_score"),
                fused_score=data["fused_score"],
                risk_category=data["risk_category"],
                uncertainty_json=json.dumps(data.get("uncertainty", {})),
                shap_json=json.dumps(data.get("shap_values", {})),
                lime_json=json.dumps(data.get("lime_explanation", {})),
                image_path=data.get("image_path"),
                image_type=data.get("image_type"),
                image_analysis_json=json.dumps(data["image_analysis"]) if data.get("image_analysis") else None,
                gradcam_path=data.get("gradcam_path"),
                is_prototype_synthetic=data.get("is_prototype_synthetic", True),
            )
            db.add(a)
            db.commit()
            db.refresh(a)
            p = db.query(PatientModel).filter(PatientModel.id == a.patient_id).first()
            return _row_to_assessment(a, p.full_name if p else None, p.patient_code if p else None)
    with _sqlite_conn() as conn:
        cur = conn.execute(
            """INSERT INTO assessments (
                patient_id, owner_user_id, assessment_type, input_payload_json,
                female_result_json, male_result_json, couple_result_json,
                rf_score, secondary_score, secondary_model_name, cnn_score, fused_score,
                risk_category, uncertainty_json, shap_json, lime_json,
                image_path, image_type, image_analysis_json, gradcam_path,
                is_prototype_synthetic, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                data["patient_id"], data["owner_user_id"], data["assessment_type"],
                json.dumps(data["input_payload"]),
                json.dumps(data["female_result"]) if data.get("female_result") else None,
                json.dumps(data["male_result"]) if data.get("male_result") else None,
                json.dumps(data["couple_result"]) if data.get("couple_result") else None,
                data.get("rf_score"), data.get("secondary_score"), data.get("secondary_model_name"),
                data.get("cnn_score"), data["fused_score"], data["risk_category"],
                json.dumps(data.get("uncertainty", {})),
                json.dumps(data.get("shap_values", {})),
                json.dumps(data.get("lime_explanation", {})),
                data.get("image_path"), data.get("image_type"),
                json.dumps(data["image_analysis"]) if data.get("image_analysis") else None,
                data.get("gradcam_path"),
                int(data.get("is_prototype_synthetic", True)), now_iso,
            ),
        )
        row = conn.execute(
            """SELECT a.*, p.full_name AS patient_name, p.patient_code AS patient_code
               FROM assessments a JOIN patients p ON a.patient_id = p.id WHERE a.id = ?""",
            (cur.lastrowid,),
        ).fetchone()
        return _row_to_assessment(row)


def get_assessment(assessment_id: int) -> Optional[dict]:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            row = (
                db.query(AssessmentModel, PatientModel)
                .join(PatientModel, AssessmentModel.patient_id == PatientModel.id)
                .filter(AssessmentModel.id == assessment_id)
                .first()
            )
            if not row:
                return None
            a, p = row
            return _row_to_assessment(a, p.full_name, p.patient_code)
    with _sqlite_conn() as conn:
        row = conn.execute(
            """SELECT a.*, p.full_name AS patient_name, p.patient_code AS patient_code
               FROM assessments a JOIN patients p ON a.patient_id = p.id WHERE a.id = ?""",
            (assessment_id,),
        ).fetchone()
        return _row_to_assessment(row)


def update_assessment_report_path(assessment_id: int, report_path: str):
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            a = db.query(AssessmentModel).filter(AssessmentModel.id == assessment_id).first()
            if a:
                a.report_path = report_path
                db.commit()
        return
    with _sqlite_conn() as conn:
        conn.execute("UPDATE assessments SET report_path = ? WHERE id = ?", (report_path, assessment_id))


def list_assessments(owner_user_id: int, role: str, assessment_type: Optional[str] = None,
                     search: Optional[str] = None) -> list:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            q = db.query(AssessmentModel, PatientModel).join(
                PatientModel, AssessmentModel.patient_id == PatientModel.id
            )
            if role != "admin":
                q = q.filter(AssessmentModel.owner_user_id == owner_user_id)
            if assessment_type:
                q = q.filter(AssessmentModel.assessment_type == assessment_type)
            rows = q.order_by(AssessmentModel.id.desc()).all()
            items = [_row_to_assessment(a, p.full_name, p.patient_code) for a, p in rows]
    else:
        with _sqlite_conn() as conn:
            sql = """SELECT a.*, p.full_name AS patient_name, p.patient_code AS patient_code
                     FROM assessments a JOIN patients p ON a.patient_id = p.id WHERE 1=1"""
            params = []
            if role != "admin":
                sql += " AND a.owner_user_id = ?"
                params.append(owner_user_id)
            if assessment_type:
                sql += " AND a.assessment_type = ?"
                params.append(assessment_type)
            sql += " ORDER BY a.id DESC"
            rows = conn.execute(sql, tuple(params)).fetchall()
            items = [_row_to_assessment(r) for r in rows]

    if search:
        s = search.strip().lower()
        items = [
            it for it in items
            if s in (it.get("patient_name") or "").lower()
            or s in (it.get("patient_code") or "").lower()
            or s in (it.get("risk_category") or "").lower()
        ]
    return items


def delete_assessment(assessment_id: int) -> bool:
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            a = db.query(AssessmentModel).filter(AssessmentModel.id == assessment_id).first()
            if not a:
                return False
            db.delete(a)
            db.commit()
            return True
    with _sqlite_conn() as conn:
        cur = conn.execute("DELETE FROM assessments WHERE id = ?", (assessment_id,))
        return cur.rowcount > 0


def log_audit(user_id: Optional[int], action: str, resource_type: str,
              resource_id: Optional[int] = None, details: Optional[str] = None):
    now_iso = _utc_now_iso()
    if HAS_SQLALCHEMY:
        with SessionLocal() as db:
            db.add(AuditLogModel(
                user_id=user_id, action=action, resource_type=resource_type,
                resource_id=resource_id, details=details,
            ))
            db.commit()
        return
    with _sqlite_conn() as conn:
        conn.execute(
            "INSERT INTO audit_logs (user_id, action, resource_type, resource_id, details, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, action, resource_type, resource_id, details, now_iso),
        )
