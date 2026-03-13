import os

from dotenv import load_dotenv
from typing import List

load_dotenv()


class Settings:
    HF_TOKEN: str = os.getenv("HF_TOKEN", "")
    QA_MODEL: str = os.getenv("HF_QA_MODEL", "Qwen/Qwen2.5-7B-Instruct")
    HF_FALLBACK_MODELS: List[str] = [
        model.strip()
        for model in os.getenv(
            "HF_FALLBACK_MODELS",
            "meta-llama/Llama-3.1-8B-Instruct",
        ).split(",")
        if model.strip()
    ]
    HF_API_BASE_URL: str = os.getenv(
        "HF_API_BASE_URL",
        "https://router.huggingface.co/v1/chat/completions",
    )
    QA_MAX_TOKENS: int = 180
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 100
    TOP_K: int = 3
    ALLOWED_ORIGINS: List[str] = ["http://localhost:5173"]


settings = Settings()
