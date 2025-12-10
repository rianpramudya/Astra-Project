# /Users/rianpramudyaamanda/Documents/ComputingProject/astraProject/backend/app/utils/config.py

from pydantic_settings import BaseSettings, SettingsConfigDict # Menggunakan SettingsConfigDict untuk pydantic v2
from dotenv import load_dotenv
import os

# Memastikan .env dimuat
load_dotenv() 

class Settings(BaseSettings):
    # 1. Database Connection (Langsung ambil dari .env)
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql+asyncpg://user:password@localhost:5432/default_db" # Fallback jika .env hilang
    )
    
    # 2. General Settings
    APP_NAME: str = os.getenv("APP_NAME", "AssetTracker")
    
    # 3. Security (Wajib di SDD)
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change_me_super_secret_key_rekomendasi_sd")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    
    # 4. WebSocket (Wajib di SDD)
    WEBSOCKET_SECRET: str = os.getenv("WEBSOCKET_SECRET", "ws_secret_astra")
    
    # 5. Simulation/3D Settings
    CONTAINER_VOLUME_TARGET: float = 0.90 # Target Utilization >= 90% (dari PRD)
    
    # Konfigurasi Pydantic v2 untuk membaca dari .env
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()