import os
import sys
from pathlib import Path
from pydantic_settings import BaseSettings

# Root directory of BE_PROJECT
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Load .env file
from dotenv import load_dotenv
env_path = PROJECT_ROOT / ".env"
load_dotenv(dotenv_path=env_path)


class Settings(BaseSettings):
    PROJECT_NAME: str = "IRCTC-Query Backend"
    VERSION: str = "2.0.0"
    API_PREFIX: str = "/api"
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # API Keys
    RAIL_RADAR_API_KEY: str = os.getenv("RAIL_RADAR_API_KEY", "rg_75495a710a984eee9d21b6f7082a25bc")
    RAIL_RADAR_BASE_URL: str = os.getenv("RAIL_RADAR_BASE_URL", "https://api.railradar.in/v1")

    # Databases
    DATABASE_URL: str = os.getenv("DATABASE_URL", "")
    REDIS_URL: str = os.getenv("REDIS_URL", "")

    # Local Model Paths
    BASE_MODEL_DIR: Path = PROJECT_ROOT / "slm" / "COLAB_TRAINED_MODEL" / "TinyLlama-1.1B-Chat-v1.0"
    LORA_ADAPTER_DIR: Path = PROJECT_ROOT / "slm" / "COLAB_TRAINED_MODEL" / "irctc_slm_lora_package" / "lora_model"
    POLICY_VECTORS_JSON: Path = PROJECT_ROOT / "db" / "policy_vectors.json"

    # CORS
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
        "*"
    ]


settings = Settings()
