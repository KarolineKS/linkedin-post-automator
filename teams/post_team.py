"""
Team de agentes para coordenar pesquisa e geração de posts.
"""
from typing import Optional

from agno.models.google import Gemini
from agno.team import Team

from agents.post_agent import build_post_agent
from agents.search_agent import build_search_agent
from app.config import Config


def build_post_team(model_id: Optional[str] = None) -> Team:
    """
    Constrói um Team de agentes para coordenar pesquisa e geração de posts.
    
    O Team coordena:
    - Search Agent: Busca informações atualizadas na web
    - Post Agent: Gera posts profissionais baseados nas informações
    
    Args:
        model_id: ID do modelo a usar. Se None, usa Config.MODEL_ID.
        
    Returns:
        Team configurado com agentes especializados.
        
    Raises:
        ValueError: Se GEMINI_API_KEY não estiver configurada.
    """
    Config.validate()
    
    model_id = model_id or Config.MODEL_ID
    
    # Cria os agentes especializados
    search_agent = build_search_agent(model_id)
    post_agent = build_post_agent(model_id)
    
    # Modelo para o Team (coordenador)
    team_model = Gemini(id=model_id, api_key=Config.GEMINI_API_KEY)
    
    return Team(
        name="LinkedIn Post Team",
        members=[search_agent, post_agent],
        model=team_model,
        instructions=(
            "Você coordena uma equipe de agentes especializados para criar posts do LinkedIn.\n\n"
            "Quando receber uma solicitação:\n"
            "1. Se o tema precisar de informações atualizadas, use o Search Agent para buscar na web\n"
            "2. Use o Post Agent para gerar um post profissional baseado nas informações coletadas\n"
            "3. O post deve ser engajador, relevante e adequado para o LinkedIn\n"
            "4. Se o prompt já contém informações pesquisadas, vá direto para o Post Agent"
        ),
    )

