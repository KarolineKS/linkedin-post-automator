"""
Aplicação Flask principal - Factory Pattern.

Este módulo contém apenas a factory function para criar a aplicação.
O entry point está em main.py.
"""
import os
from pathlib import Path
from flask import Flask, render_template

from app.config import Config
from app.api import api_bp


def create_app(config_object: type = Config) -> Flask:
    """
    Factory function para criar a aplicação Flask.
    
    Args:
        config_object: Classe de configuração a usar.
        
    Returns:
        Instância configurada da aplicação Flask.
    """
    # Caminhos para templates e static (dentro de app/)
    app_dir = Path(__file__).parent
    template_dir = app_dir / 'templates'
    static_dir = app_dir / 'static'
    
    app = Flask(
        __name__,
        template_folder=str(template_dir),
        static_folder=str(static_dir)
    )
    
    # Configurações
    app.config['SECRET_KEY'] = config_object.SECRET_KEY
    app.config['MAX_CONTENT_LENGTH'] = config_object.MAX_CONTENT_LENGTH
    
    # Registrar blueprints
    app.register_blueprint(api_bp)
    
    # Rota principal - interface web
    @app.route('/')
    def index():
        """Rota principal que renderiza a interface web."""
        return render_template('index.html')
    
    # Health check
    @app.route('/health')
    def health():
        """Endpoint de health check."""
        return {'status': 'ok', 'service': 'linkedin-post-automator'}, 200
    
    return app
