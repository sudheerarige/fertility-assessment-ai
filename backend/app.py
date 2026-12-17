"""
Primary FastAPI Entry Point for Fertility Assessment AI.
Run with: uvicorn app:app --reload --host 0.0.0.0 --port 8000
"""
import os
import sys
from typing import Optional

from fastapi import Depends, FastAPI, File, Header, HTTPException, Query, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config
from database.db import init_db
from services import api_handlers

FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))

app = FastAPI(
    title="Fertility Assessment AI API",
    description=(
        "Research & clinical decision-support API for Female, Male, and Couple-Level "
        "fertility risk assessment with SHAP, LIME, Grad-CAM, and A4 PDF reports."
    ),
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.FRONTEND_ORIGINS,
    allow_origin_regex=r"https://.*\.vercel\.app|https?://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()


@app.on_event("startup")
def on_startup():
    init_db()


def _current_user(authorization: Optional[str] = Header(default=None)) -> dict:
    try:
        return api_handlers.authenticate_header(authorization)
    except api_handlers.ApiError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail)


def _exec(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except api_handlers.ApiError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.detail)


@app.get("/")
def root():
    index_path = os.path.join(FRONTEND_DIST, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"status": "ok", "service": "Fertility Assessment AI API", "version": "2.0.0"}


@app.get("/api/health")
def health():
    return {"status": "healthy"}


@app.get("/api/system/status")
def system_status():
    return api_handlers.handle_system_status()


@app.post("/api/auth/register")
def register(payload: dict):
    return _exec(api_handlers.handle_register, payload)


@app.post("/api/auth/login")
def login(payload: dict):
    return _exec(api_handlers.handle_login, payload)


@app.get("/api/auth/me")
def me(user: dict = Depends(_current_user)):
    return api_handlers._safe_user(user)


@app.put("/api/auth/privacy")
def update_privacy(payload: dict, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_update_privacy, user, payload)


@app.get("/api/dashboard/summary")
def dashboard_summary(user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_dashboard_summary, user)


@app.get("/api/patients")
def list_patients(user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_list_patients, user)


@app.post("/api/patients")
def create_patient(payload: dict, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_create_patient, user, payload)


@app.delete("/api/patients/{patient_id}")
def delete_patient(patient_id: int, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_delete_patient, user, patient_id)


@app.post("/api/upload/image")
async def upload_image(
    image_type: str = Query(...),
    file: UploadFile = File(...),
    user: dict = Depends(_current_user),
):
    raw = await file.read()
    return _exec(api_handlers.handle_upload_image, user, image_type, file.filename or "", raw)


@app.post("/api/assessments/female")
def assess_female(payload: dict, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_run_assessment, user, "female", payload)


@app.post("/api/assessments/male")
def assess_male(payload: dict, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_run_assessment, user, "male", payload)


@app.post("/api/assessments/couple")
def assess_couple(payload: dict, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_run_assessment, user, "couple", payload)


@app.post("/api/assessments/seed-samples")
def seed_samples(user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_seed_samples, user)


@app.get("/api/assessments")
def list_assessments(
    assessment_type: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    user: dict = Depends(_current_user),
):
    return _exec(api_handlers.handle_list_assessments, user, assessment_type, search)


@app.get("/api/assessments/{assessment_id}")
def get_assessment(assessment_id: int, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_get_assessment, user, assessment_id)


@app.delete("/api/assessments/{assessment_id}")
def delete_assessment(assessment_id: int, user: dict = Depends(_current_user)):
    return _exec(api_handlers.handle_delete_assessment, user, assessment_id)


@app.get("/api/reports/{assessment_id}/pdf")
def download_pdf(assessment_id: int, user: dict = Depends(_current_user)):
    path = _exec(api_handlers.handle_generate_pdf, user, assessment_id)
    return FileResponse(path, media_type="application/pdf", filename=f"fertility_report_{assessment_id}.pdf")


if os.path.isdir(os.path.join(FRONTEND_DIST, "assets")):
    app.mount("/assets", StaticFiles(directory=os.path.join(FRONTEND_DIST, "assets")), name="assets")


@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    if full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API route not found")
    candidate = os.path.join(FRONTEND_DIST, full_path)
    if os.path.isfile(candidate):
        return FileResponse(candidate)
    index_path = os.path.join(FRONTEND_DIST, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    raise HTTPException(status_code=404, detail="Frontend build not found. Run `npm run build` in frontend/.")
