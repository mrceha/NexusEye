# NexusEye — Copyright (c) 2026 mrceha (https://github.com/mrceha)
# Licensed under AGPL-3.0. See LICENSE and NOTICE files.
# Attribution required — see NOTICE for terms.

"""
NexusEye — Configuration & Environment Settings
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── App ──────────────────────────────────────────────
    APP_NAME: str = "NexusEye"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "nexuseye-change-this-secret-key-in-production"
    
    # ── API ──────────────────────────────────────────────
    API_PREFIX: str = "/api"
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]
    
    # ── Auth ─────────────────────────────────────────────
    JWT_SECRET: str = "nexuseye-jwt-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    # ── PostgreSQL ───────────────────────────────────────
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "nexuseye"
    POSTGRES_PASSWORD: str = "nexuseye"
    POSTGRES_DB: str = "nexuseye"
    
    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    @property
    def DATABASE_URL_SYNC(self) -> str:
        return (
            f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
        )
    
    # ── Elasticsearch ────────────────────────────────────
    ES_HOST: str = "localhost"
    ES_PORT: int = 9200
    ES_SCHEME: str = "http"
    ES_INDEX_DEVICES: str = "nexuseye-devices"
    ES_INDEX_BANNERS: str = "nexuseye-banners"
    
    @property
    def ES_URL(self) -> str:
        return f"{self.ES_SCHEME}://{self.ES_HOST}:{self.ES_PORT}"
    
    # ── Redis ────────────────────────────────────────────
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @property
    def CELERY_BROKER_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/1"
    
    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/2"
    
    # ── Scanner ──────────────────────────────────────────
    SCAN_CONCURRENCY: int = 500
    SCAN_TIMEOUT: float = 3.0
    SCAN_MAX_TARGETS: int = 65536
    SCAN_RATE_LIMIT: int = 1000  # packets per second for masscan
    NMAP_PATH: str = "nmap"
    MASSCAN_PATH: str = "masscan"
    
    # ── GeoIP ────────────────────────────────────────────
    GEOIP_DB_PATH: str = str(Path(__file__).parent.parent / "data" / "GeoLite2-City.mmdb")
    GEOIP_ASN_PATH: str = str(Path(__file__).parent.parent / "data" / "GeoLite2-ASN.mmdb")
    
    class Config:
        env_file = ".env"
        env_prefix = "NEXUSEYE_"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
