from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    # App
    APP_NAME: str = "SPS-BI API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database
    DATABASE_URL: str = "mssql+pyodbc://sa:StrongPass123!@db/bipolizas?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes"

    # JWT
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # Encryption
    ENCRYPTION_KEY: str = "change-me-32-byte-key-in-prod!!"

    # Session (required by authlib PKCE state)
    SESSION_SECRET_KEY: str = "change-me-session-secret"

    # CORS
    CORS_ALLOWED_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    # OIDC / Azure AD
    OIDC_CLIENT_ID: str = ""
    OIDC_CLIENT_SECRET: str = ""
    OIDC_REDIRECT_URI: str = "http://localhost:8000/api/v1/auth/callback"
    OIDC_POST_LOGOUT_REDIRECT_URI: str = "http://localhost:5173/login"
    AZURE_AD_TENANT_ID: str = ""
    AZURE_AD_CLIENT_ID: str = ""
    AZURE_AD_CLIENT_SECRET: str = ""

    # Frontend
    FRONTEND_URL: str = "http://localhost:5173"

    # Email / SMTP
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_SENDING_ENABLED: bool = False
    NOTIFICATION_EMAILS: str = ""

    # Celery / Redis
    REDIS_URL: str = "redis://redis:6379/0"

    # Scheduler
    SCHEDULER_GLOBAL_ENABLED: bool = False

    # Sinisters
    SINISTER_AMOUNT_THRESHOLD: float = 0.0

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


settings = Settings()
