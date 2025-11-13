from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Flint-like Nutrition API"
    API_V1_PREFIX: str = "/api/v1"

    # BD (SQLite por ahora)
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./flint.db"

    # 👇 AÑADIMOS ESTE CAMPO
    OPENAI_API_KEY: str | None = None

    # Configuración de pydantic-settings
    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",  # ignora variables extra en .env
    )


settings = Settings()
