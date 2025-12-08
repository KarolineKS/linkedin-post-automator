"""
API FastAPI para LinkedIn Post Automator.

Este pacote contém as rotas da API REST organizadas por funcionalidade.
"""
from fastapi import APIRouter

# Router principal da API
router = APIRouter()

# Importa e registra as rotas
from . import posts, tools

# Registra os routers
router.include_router(posts.router)
router.include_router(tools.router)

__all__ = ['router']
