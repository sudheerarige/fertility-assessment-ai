"""
Flask WSGI Entry Point sharing exact business logic with FastAPI (`app.py`).
Allows local execution & pytest integration testing in environments without FastAPI/Uvicorn.
Run with: python flask_app.py
"""
import functools
import os
import sys

from flask import Flask, g, jsonify, request, send_file, send_from_directory

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import config
from database.db import init_db
from services import api_handlers

FRONTEND_DIST = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "dist"))
app = Flask(__name__, static_folder=None)
init_db()


@app.after_request
def add_cors_headers(resp):
    origin = request.headers.get("Origin", "*")
    resp.headers["Access-Control-Allow-Origin"] = origin
    resp.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type"
    resp.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS"
    resp.headers["Access-Control-Allow-Credentials"] = "true"
    return resp


@app.errorhandler(api_handlers.ApiError)
def handle_api_error(err: api_handlers.ApiError):
    return jsonify({"detail": err.detail}), err.status_code


def require_auth(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        if request.method == "OPTIONS":
            return "", 204
        g.user = api_handlers.authenticate_header(request.headers.get("Authorization"))
        return fn(*args, **kwargs)
    return wrapper


@app.route("/", methods=["GET"])
def root():
    index_path = os.path.join(FRONTEND_DIST, "index.html")
    if os.path.exists(index_path):
        return send_file(index_path)
    return jsonify({"status": "ok", "service": "Fertility Assessment AI API (Flask Runner)", "version": "2.0.0"})


@app.route("/<path:subpath>", methods=["GET"])
def serve_spa(subpath: str):
    if subpath.startswith("api/"):
        return jsonify({"detail": "Not found"}), 404
    candidate = os.path.join(FRONTEND_DIST, subpath)
    if os.path.isfile(candidate):
        return send_from_directory(FRONTEND_DIST, subpath)
    index_path = os.path.join(FRONTEND_DIST, "index.html")
    if os.path.exists(index_path):
        return send_file(index_path)
    return jsonify({"detail": "Frontend build not found. Run `npm run build` in frontend/."}), 404


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy"})


@app.route("/api/system/status", methods=["GET"])
def system_status():
    return jsonify(api_handlers.handle_system_status())


@app.route("/api/auth/register", methods=["POST", "OPTIONS"])
def register():
    if request.method == "OPTIONS":
        return "", 204
    return jsonify(api_handlers.handle_register(request.get_json(force=True) or {}))


@app.route("/api/auth/login", methods=["POST", "OPTIONS"])
def login():
    if request.method == "OPTIONS":
        return "", 204
    return jsonify(api_handlers.handle_login(request.get_json(force=True) or {}))


@app.route("/api/auth/me", methods=["GET", "OPTIONS"])
@require_auth
def me():
    return jsonify(api_handlers._safe_user(g.user))


@app.route("/api/auth/privacy", methods=["PUT", "OPTIONS"])
@require_auth
def update_privacy():
    return jsonify(api_handlers.handle_update_privacy(g.user, request.get_json(force=True) or {}))


@app.route("/api/dashboard/summary", methods=["GET", "OPTIONS"])
@require_auth
def dashboard_summary():
    return jsonify(api_handlers.handle_dashboard_summary(g.user))


@app.route("/api/patients", methods=["GET", "POST", "OPTIONS"])
@require_auth
def patients():
    if request.method == "GET":
        return jsonify(api_handlers.handle_list_patients(g.user))
    return jsonify(api_handlers.handle_create_patient(g.user, request.get_json(force=True) or {}))


@app.route("/api/patients/<int:patient_id>", methods=["DELETE", "OPTIONS"])
@require_auth
def delete_patient(patient_id: int):
    return jsonify(api_handlers.handle_delete_patient(g.user, patient_id))


@app.route("/api/upload/image", methods=["POST", "OPTIONS"])
@require_auth
def upload_image():
    image_type = request.args.get("image_type", "")
    f = request.files.get("file")
    if not f:
        raise api_handlers.ApiError(400, "No file provided.")
    return jsonify(api_handlers.handle_upload_image(g.user, image_type, f.filename or "", f.read()))


@app.route("/api/assessments/<assessment_type>", methods=["POST", "OPTIONS"])
@require_auth
def run_assessment_route(assessment_type: str):
    if assessment_type == "seed-samples":
        return jsonify(api_handlers.handle_seed_samples(g.user))
    return jsonify(api_handlers.handle_run_assessment(g.user, assessment_type, request.get_json(force=True) or {}))


@app.route("/api/assessments", methods=["GET", "OPTIONS"])
@require_auth
def list_assessments():
    atype = request.args.get("assessment_type")
    search = request.args.get("search")
    return jsonify(api_handlers.handle_list_assessments(g.user, atype, search))


@app.route("/api/assessments/<int:assessment_id>", methods=["GET", "DELETE", "OPTIONS"])
@require_auth
def assessment_detail(assessment_id: int):
    if request.method == "DELETE":
        return jsonify(api_handlers.handle_delete_assessment(g.user, assessment_id))
    return jsonify(api_handlers.handle_get_assessment(g.user, assessment_id))


@app.route("/api/reports/<int:assessment_id>/pdf", methods=["GET", "OPTIONS"])
@require_auth
def download_pdf(assessment_id: int):
    path = api_handlers.handle_generate_pdf(g.user, assessment_id)
    return send_file(path, mimetype="application/pdf", as_attachment=True, download_name=f"fertility_report_{assessment_id}.pdf")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8000")), debug=False)
