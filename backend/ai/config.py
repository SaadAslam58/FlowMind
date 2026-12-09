"""AI settings, read from backend/.env (or the real environment on Vercel) through pydantic-settings.

    OPENAI_API_KEY=sk-...          required for the AI features (notes, tests, questions)
    OPENAI_MODEL=gpt-5.6-luna      optional
    OPENAI_MOCK_MODE=true/false    optional, see is_mock_mode

Without a key, FlowMind still works (you can read, search, test and track the sample note); the AI
buttons explain how to add the key. Nothing is sent to OpenAI and nothing is spent.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# backend/.env, wherever uvicorn is started from.
ENV_FILE = Path(__file__).resolve().parent.parent / ".env"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    openai_api_key: str = ""
    openai_model: str = "gpt-5.6-luna"
    # Mock mode is an explicit flag first ("true" / "false"); only when unset is it inferred from a missing or
    # placeholder key, so a deployment with a real key never silently falls into mock mode.
    openai_mock_mode: str = ""
    openai_timeout_seconds: float = 90.0     # writing notes from a long deck can take a while
    openai_max_retries: int = 1

    max_source_chars: int = 60_000           # slide text sent to the AI (about 15k words)
    max_question_chars: int = 1000
    # OpenAI tracing (a debugging dashboard on platform.openai.com). Off by default; when on, contents are
    # still left out.
    ai_tracing: bool = False

    @property
    def is_mock_mode(self) -> bool:
        explicit = self.openai_mock_mode.strip().lower()
        if explicit in ("true", "1", "yes"):
            return True
        if explicit in ("false", "0", "no"):
            return False
        key = self.openai_api_key.strip()
        return not key or key.startswith("sk-your") or key == "changeme"

    @property
    def ai_enabled(self) -> bool:
        return not self.is_mock_mode


@lru_cache
def get_settings() -> Settings:
    return Settings()


NOT_SET_UP = (
    "The AI isn't set up yet. Put your OpenAI key after OPENAI_API_KEY= in backend/.env "
    "(or in your Vercel project's Environment Variables) and restart the backend."
)
