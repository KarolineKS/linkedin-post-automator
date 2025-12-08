"""
Configurações da aplicação
"""
import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configurações da aplicação"""
    
    # API Keys
    GEMINI_API_KEY: Optional[str] = os.getenv("GEMINI_API_KEY")
    MODEL_ID: str = os.getenv("MODEL_ID")
    
    # Flask
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    PORT: int = int(os.getenv("PORT", 8080))
    MAX_CONTENT_LENGTH: int = 16 * 1024 * 1024  # 16MB
    
    @classmethod
    def validate(cls) -> None:
        """Valida se as configurações obrigatórias estão presentes"""
        if not cls.GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY não configurada! "
                "Configure no arquivo .env ou variável de ambiente."
            )

