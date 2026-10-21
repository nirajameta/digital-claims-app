from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    service_name: str = "api-gateway"
    log_level: str = "INFO"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    auth_service_url: str = "http://localhost:8001"
    claims_service_url: str = "http://localhost:8002"
    notification_service_url: str = "http://localhost:8003"


settings = Settings()
