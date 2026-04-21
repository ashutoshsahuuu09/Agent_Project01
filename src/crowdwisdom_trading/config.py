from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    openrouter_api_key: str | None = Field(default=None, alias="OPENROUTER_API_KEY")
    openrouter_model: str = Field(
        default="meta-llama/llama-3.1-8b-instruct:free", alias="OPENROUTER_MODEL"
    )
    apify_token: str | None = Field(default=None, alias="APIFY_TOKEN")
    apify_ohlcv_actor_id: str | None = Field(default=None, alias="APIFY_OHLCV_ACTOR_ID")
    database_path: str = Field(default="./runtime/predictions.db", alias="DATABASE_PATH")
    risk_free_bet_size: float = Field(default=100.0, alias="RISK_FREE_BET_SIZE")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")


settings = Settings()
