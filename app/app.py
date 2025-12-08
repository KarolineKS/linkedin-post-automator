"""
Aplicação FastAPI principal - Factory Pattern.

Este módulo contém apenas a factory function para criar a aplicação.
O entry point está em main.py.
"""
from pathlib import Path
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse

from app.config import Config
from app.api import router as api_router


def create_app(config_object: type = Config) -> FastAPI:
    """
    Factory function para criar a aplicação FastAPI.
    
    Args:
        config_object: Classe de configuração a usar.
        
    Returns:
        Instância configurada da aplicação FastAPI.
    """
    # Caminhos para templates e static (dentro de app/)
    app_dir = Path(__file__).parent
    static_dir = app_dir / 'static'
    template_dir = app_dir / 'templates'
    
    app = FastAPI(
        title="LinkedIn Post Automator API",
        description="API REST para geração de posts do LinkedIn usando Agno e Gemini",
        version="1.0.0",
        docs_url="/api/v1/docs",  
        redoc_url="/api/v1/redoc", 
        openapi_url="/api/v1/openapi.json"
    )
    
    # Montar arquivos estáticos
    if static_dir.exists():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")
    
    # Registrar rotas da API
    app.include_router(api_router, prefix="/api/v1", tags=["API"])
    
    # Rota principal - interface web
    @app.get("/", response_class=HTMLResponse)
    async def index():
        """Rota principal que renderiza a interface web."""
        template_path = template_dir / "index.html"
        if template_path.exists():
            return template_path.read_text(encoding="utf-8")
        return "<h1>LinkedIn Post Automator</h1><p>Interface web em desenvolvimento</p>"
    
    # Health check
    @app.get("/health")
    async def health():
        """Endpoint de health check."""
        return {"status": "ok", "service": "linkedin-post-automator"}
    
    return app
