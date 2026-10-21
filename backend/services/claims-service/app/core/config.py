from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "claims-service"
    log_level: str = "INFO"
    database_url: str = "postgresql+psycopg2://insurance:insurance@localhost:5432/claims_db"
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    redis_url: str = "redis://localhost:6379/0"
    upload_dir: str = "./uploads"
    max_upload_bytes: int = 5 * 1024 * 1024
    max_files: int = 5
    allowed_content_types: str = "application/pdf,image/jpeg,image/png,image/jpg"


settings = Settings()
