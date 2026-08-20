import os
from datetime import timedelta

# ─── Flask Core ──────────────────────────────────────────────────────────────
SECRET_KEY = os.environ.get("SECRET_KEY", "insider-threat-ultra-secret-key-2024!")
DEBUG = os.environ.get("DEBUG", "True") == "True"

# ─── Database ────────────────────────────────────────────────────────────────
SQLALCHEMY_DATABASE_URI = os.environ.get(
    "DATABASE_URL", "sqlite:///insider.db"
)
SQLALCHEMY_TRACK_MODIFICATIONS = False

# ─── Session ─────────────────────────────────────────────────────────────────
PERMANENT_SESSION_LIFETIME = timedelta(hours=8)
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Lax"

# ─── Rate Limiting ────────────────────────────────────────────────────────────
RATELIMIT_DEFAULT = "200 per day;50 per hour"
RATELIMIT_STORAGE_URL = "memory://"

# ─── WTForms ─────────────────────────────────────────────────────────────────
WTF_CSRF_ENABLED = True

# ─── Zero-Trust Risk Thresholds ──────────────────────────────────────────────
RISK_THRESHOLD_HIGH   = 0.75   # Block / lock
RISK_THRESHOLD_MEDIUM = 0.50   # Warn / extra MFA
RISK_THRESHOLD_LOW    = 0.25   # Log only

# ─── ML Model ─────────────────────────────────────────────────────────────────
ML_MODEL_PATH = os.path.join(os.path.dirname(__file__), "ml", "saved_model.pkl")
ML_RETRAIN_INTERVAL = 3600     # seconds between automatic retrains