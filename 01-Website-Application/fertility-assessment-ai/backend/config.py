import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Database: SQLite by default for local dev; MySQL via DATABASE_URL in production
# Example MySQL URL: mysql+pymysql://user:password@localhost:3306/fertility_assessment_ai
DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{os.path.join(BASE_DIR, 'database', 'fertility_assessment_ai.db')}"
)

SQLITE_DB_PATH = os.environ.get(
    "SQLITE_DB_PATH",
    os.path.join(BASE_DIR, "database", "fertility_assessment_ai.db")
)

UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
REPORT_DIR = os.path.join(BASE_DIR, "reports")
MODEL_DIR = os.path.join(BASE_DIR, "models", "artifacts")

for _d in (os.path.dirname(SQLITE_DB_PATH), UPLOAD_DIR, REPORT_DIR, MODEL_DIR):
    os.makedirs(_d, exist_ok=True)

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
