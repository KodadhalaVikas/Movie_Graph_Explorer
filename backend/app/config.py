"""
Centralised configuration. All secrets/connection details are read from
environment variables (loaded from a local .env file that is NOT committed
to git — see .env.example) so no credentials ever live in source code.
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    cognodb_uri: str
    cognodb_user: str = "cognodb"
    cognodb_password: str
    frontend_origin: str = "http://localhost:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
