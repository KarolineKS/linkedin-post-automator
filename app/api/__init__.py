"""
API Flask para LinkedIn Post Automator.

Este pacote contém as rotas da API REST organizadas por funcionalidade.
"""
from flask import Blueprint
from flask_restx import Api

# Blueprint para a API
api_bp = Blueprint('api', __name__, url_prefix='/api/v1')

# Flask-RESTX
api = Api(
    api_bp,
    version='1.0',
    title='LinkedIn Post Automator API',
    description='API REST para geração de posts do LinkedIn usando Agno e Gemini',
    doc='/docs'
)

# Namespaces
ns_posts = api.namespace('posts', description='Operações relacionadas a posts')
ns_tools = api.namespace('tools', description='Ferramentas auxiliares')

# Importa e registra as rotas
from . import posts, tools

__all__ = ['api_bp', 'api', 'ns_posts', 'ns_tools']
