from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_name: str = "Event Ticket Booking API"
    secret_key: str = "CHANGE_THIS_SECRET_BEFORE_DEPLOYMENT"
    access_token_expire_minutes: int = 60
    database_url: str = "sqlite:///./event_booking.db"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
