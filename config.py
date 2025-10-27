"""
应用配置文件
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""
    
    # OpenAI API配置
    openai_api_key: str = ""
    openai_api_base: str = "https://sg.uiuiapi.com/v1"
    openai_model: str = "gpt-4o"
    
    # 数据库配置
    database_url: str = "sqlite:///./sales.db"
    
    # 应用配置
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    debug: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

