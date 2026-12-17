import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IS_VERCEL = bool(os.environ.get("VERCEL") or os.environ.get("VERCEL_ENV"))
_WRITABLE_ROOT = "/tmp" if IS_VERCEL else BASE_DIR

# Database: SQLite by default for local dev (/tmp on Vercel serverless); MySQL/Postgres via DATABASE_URL in production
# Example MySQL URL: mysql+pymysql://user:password@localhost:3306/fertility_assessment_ai
SQLITE_DB_PATH = os.environ.get(
    "SQLITE_DB_PATH",
    os.path.join(_WRITABLE_ROOT, "fertility_assessment_ai.db" if IS_VERCEL else os.path.join("database", "fertility_assessment_ai.db"))
)

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{SQLITE_DB_PATH}"
)

UPLOAD_DIR = os.path.join(_WRITABLE_ROOT, "uploads")
REPORT_DIR = os.path.join(_WRITABLE_ROOT, "reports")
MODEL_DIR = os.path.join(BASE_DIR, "models", "artifacts")
RUNTIME_MODEL_DIR = os.path.join(_WRITABLE_ROOT, "models_artifacts") if IS_VERCEL else MODEL_DIR

for _d in (os.path.dirname(SQLITE_DB_PATH), UPLOAD_DIR, REPORT_DIR, MODEL_DIR, RUNTIME_MODEL_DIR):
    if _d:
        try:
            os.makedirs(_d, exist_ok=True)
        except OSError:
            pass

# Security & Privacy
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-change-this-in-production-fertility-ai-2026")
TOKEN_EXPIRY_SECONDS = int(os.environ.get("TOKEN_EXPIRY_SECONDS", "86400"))  # 24 hours
DEFAULT_RETENTION_DAYS = int(os.environ.get("DATA_RETENTION_DAYS", "90"))

# Upload restrictions
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}
ALLOWED_IMAGE_TYPES = {"ultrasound", "embryo", "semen"}
MAX_UPLOAD_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))  # 10 MB

# CORS
FRONTEND_ORIGINS = os.environ.get(
    "FRONTEND_ORIGINS",
    "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173"
).split(",")
