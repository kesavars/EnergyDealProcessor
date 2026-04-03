"""Runtime configuration for Part 1."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class AppConfig:
    openai_api_key: str
    openai_model: str

    @staticmethod
    def from_env() -> "AppConfig":
        api_key = os.environ.get("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set")
        model = os.environ.get("OPENAI_MODEL", "").strip()
        if not model:
            raise EnvironmentError("OPENAI_MODEL is not set")
        return AppConfig(openai_api_key=api_key, openai_model=model)
