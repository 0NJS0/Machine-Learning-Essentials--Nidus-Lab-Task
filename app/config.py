from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", extra="ignore")

    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    database_url: str = "postgresql://niduslab:niduslab@localhost:5432/niduslab"

    llm_model: str = "nvidia/nemotron-3.5-super-vl:free"
    llm_fallbacks: str = "google/gemma-4-31b-it:free"
    vision_model: str = "google/gemma-4-31b-it:free"
    embed_model: str = "nvidia/nemotron-3.5-embed-8b:free"
    llm_timeout_s: float = 60.0

    pdf_path: Path = ROOT / "Machine_Learning_Essentials.pdf"
    data_dir: Path = ROOT / "data"

    # Build the index on startup when the database is empty (used by Docker).
    auto_ingest: bool = True

    top_k: int = 6
    # Questions whose best match is weaker than this never reach the LLM.
    # Tuned on the out-of-book test questions; see README "Saying I don't know".
    min_similarity: float = 0.30

    @property
    def models(self) -> list[str]:
        extra = [m.strip() for m in self.llm_fallbacks.split(",") if m.strip()]
        return [self.llm_model, *[m for m in extra if m != self.llm_model]]


@lru_cache
def get_settings() -> Settings:
    return Settings()
