from pydantic_settings import BaseSettings
from pathlib import Path

class Settings(BaseSettings):
    anthropic_api_key: str | None = None

    model_config = {"env_prefix": "ANTHROPIC_", "env_file": str(Path(__file__).resolve().parent.parent.parent / ".env")}

settings = Settings()