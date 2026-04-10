from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore", protected_namespaces=("settings_",))

    # App
    app_env: str = "development"
    secret_key: str = "dev-secret-key-change-in-production"
    access_token_expire_minutes: int = 60

    # MWS GPT
    mws_gpt_api_key: str = "sk-ewgiaPC3A6pPDYHwR8siVA"
    mws_gpt_base_url: str = "https://api.gpt.mws.ru/v1/"

    # Model names (actual MWS GPT model IDs)
    model_text: str = "qwen3-235b-a22b-instruct"
    model_vlm: str = "cotype-pro-vl-32b"
    model_asr: str = "whisper-turbo-local-preview"
    model_embedding: str = "bge-m3"
    model_image_gen: str = "sd3.5-large-image"

    # Database
    database_url: str = "postgresql+asyncpg://gpthub:gpthub_pass@localhost:5432/gpthub"

    # Redis
    redis_url: str = "redis://localhost:6379/0"

    # ChromaDB
    chroma_host: str = "localhost"
    chroma_port: int = 8001

    # MinIO
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "gpthub-files"
    minio_secure: bool = False

    # Search
    yandex_search_api_key: str = ""
    google_search_api_key: str = ""
    google_search_cx: str = ""

    # CORS
    cors_origins: str = "http://localhost:3000,http://localhost:5173"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",")]


settings = Settings()
