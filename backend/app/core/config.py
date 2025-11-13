from pydantic_settings import BaseSettings  # 👈 OJO: ahora viene de pydantic_settings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Flint-like Nutrition API"
    API_V1_PREFIX: str = "/api/v1"
    # Para empezar usamos SQLite en un archivo local
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./flint.db"

    class Config:
        env_file = ".env"


settings = Settings()
