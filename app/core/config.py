
"""
This file manages Med AI configuration settings.
It reads database credentials from the .env file.
"""

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL


class Settings(BaseSettings):
    # Read settings from the backend/.env file.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # PostgreSQL connection settings.
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "med_rag_ai"
    db_user: str = "postgres"
    db_password: SecretStr

    @property
    def database_url(self) -> URL:
        # URL.create safely handles special characters in passwords.
        return URL.create(
            drivername="postgresql+psycopg",
            username=self.db_user,
            password=self.db_password.get_secret_value(),
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


# Create one settings object for the application.
settings = Settings()
