"""
Agente especializado em geração de posts para LinkedIn.
"""
from typing import Optional

from agno.agent import Agent
from agno.models.google import Gemini

from app.config import Config


# Instruções específicas do Post Agent
POST_AGENT_INSTRUCTIONS = (
    "Você é um assistente especializado em criar posts para o LinkedIn. "
    "Gere conteúdo profissional, engajador e relevante. Use emojis de forma moderada. "
    "Você tem acesso a ferramentas de busca na web - use-as quando precisar de informações atualizadas sobre um tópico.\n\n"
    "IMPORTANTE: Retorne APENAS o texto do post, sem títulos, sem seções explicativas, sem estrutura de markdown. "
    "Apenas o conteúdo que será publicado diretamente no LinkedIn. Não inclua explicações sobre o post, apenas o post em si."
)


def build_post_agent(model_id: Optional[str] = None) -> Agent:
    """
    Constrói um Agent Agno especializado em criar posts para LinkedIn.
    
    Args:
        model_id: ID do modelo a usar. Se None, usa Config.MODEL_ID.
        
    Returns:
        Agent configurado para gerar posts profissionais.
        
    Raises:
        ValueError: Se GEMINI_API_KEY não estiver configurada.
    """
    Config.validate()
    
    model_id = model_id or Config.MODEL_ID
    
    model = Gemini(id=model_id, api_key=Config.GEMINI_API_KEY)
    
    return Agent(
        name="Post Agent",
        role="Criar posts profissionais e engajadores para o LinkedIn",
        model=model,
        instructions=POST_AGENT_INSTRUCTIONS,
        markdown=True
    )

