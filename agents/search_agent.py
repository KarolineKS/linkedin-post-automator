"""
Agente especializado em pesquisa web usando DuckDuckGo.
"""
from typing import Optional

from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.duckduckgo import DuckDuckGoTools

from app.config import Config


def build_search_agent(model_id: Optional[str] = None) -> Agent:
    """
    Constrói um Agent Agno especializado em pesquisa web.
    
    Usa DuckDuckGoTools nativo do Agno para buscar informações atualizadas.
    
    Args:
        model_id: ID do modelo a usar. Se None, usa Config.MODEL_ID.
        
    Returns:
        Agent configurado com DuckDuckGoTools e modelo Gemini.
        
    Raises:
        ValueError: Se GEMINI_API_KEY não estiver configurada.
    """
    Config.validate()
    
    model_id = model_id or Config.MODEL_ID
    
    model = Gemini(id=model_id, api_key=Config.GEMINI_API_KEY)
    
    return Agent(
        name="Search Agent",
        role="Buscar informações atualizadas na web sobre tópicos solicitados",
        model=model,
        tools=[DuckDuckGoTools()],
        markdown=True
    )

