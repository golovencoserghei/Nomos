from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://brizy:brizy_secret@localhost:5432/brizy_memory"
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    qdrant_collection: str = "artifacts"

    secret_key: str = "change_me_in_production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60 * 24 * 7  # 7 days

    allowed_origins: str = "http://localhost:3000"

    embedding_model: str = "all-MiniLM-L6-v2"
    chunk_max_tokens: int = 512

    github_token: str = ""
    github_repos: str = ""
    collector_poll_interval_min: int = 15

    @property
    def github_repo_list(self) -> list[str]:
        return [r.strip() for r in self.github_repos.split(",") if r.strip()]

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
