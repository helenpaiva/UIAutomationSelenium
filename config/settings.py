"""Environment-backed configuration.

Credentials come from a gitignored .env file, never from source.
"""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent

# override=True so .env wins over ambient shell variables. Without it, a
# variable already set in the OS environment silently shadows the .env value.
load_dotenv(PROJECT_ROOT / ".env", override=True)


class ConfigError(RuntimeError):
    """Raised when configuration is missing or unsafe to run with."""


@dataclass(frozen=True)
class Settings:
    base_url: str
    username: str
    password: str
    app_env: str
    headless: bool
    screenshot_dir: Path

    @classmethod
    def from_env(cls) -> "Settings":
        missing = [
            key
            for key in ("BASE_URL", "APP_USERNAME", "APP_PASSWORD")
            if not os.getenv(key)
        ]
        if missing:
            raise ConfigError(
                f"Missing required setting(s): {', '.join(missing)}. "
                f"Copy .env.example to .env and fill them in."
            )

        app_env = os.getenv("APP_ENV", "staging").strip().lower()

        # v1 is scoped to staging only. This guard exists so a stray .env cannot
        # cause the suite to create real contracts against production.
        if app_env != "staging":
            raise ConfigError(
                f"APP_ENV is '{app_env}', but this suite is scoped to 'staging' only. "
                f"Creating real contracts is out of scope for v1 — refusing to run."
            )

        return cls(
            base_url=os.environ["BASE_URL"],
            username=os.environ["APP_USERNAME"],
            password=os.environ["APP_PASSWORD"],
            app_env=app_env,
            headless=os.getenv("HEADLESS", "false").strip().lower() == "true",
            screenshot_dir=PROJECT_ROOT / "screenshots",
        )

    def __repr__(self) -> str:
        # Never let credentials reach a log or a pytest traceback.
        return (
            f"Settings(base_url={self.base_url!r}, app_env={self.app_env!r}, "
            f"username=<hidden>, password=<hidden>, headless={self.headless})"
        )
