from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "Mini Sigma"
    database_url: str = "postgresql://minisigma:minisigma@postgres:5432/minisigma_db"
    redis_url: str = "redis://redis:6379/0"
    jwt_secret: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24
    query_cache_ttl_seconds: int = 300
    max_query_rows: int = 10_000
    upload_dir: str = "/tmp/minisigma/uploads"

    class Config:
        env_file = ".env"


settings = Settings()
