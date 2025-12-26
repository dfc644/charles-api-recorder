from pydantic import BaseSettings
from typing import List

class Settings(BaseSettings):
    """应用配置"""
    
    # 服务器配置
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    
    # 数据库配置
    DATABASE_URL: str = "sqlite:///./charles_recorder.db"
    
    # CORS配置
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ]
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()