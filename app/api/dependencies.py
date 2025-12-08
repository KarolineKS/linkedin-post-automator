"""
Dependencies do FastAPI para reutilização de recursos.

Usa dependency injection para reutilizar instâncias de agentes e teams,
melhorando a performance e seguindo boas práticas do FastAPI.
"""
from functools import lru_cache
from typing import Optional

from teams.post_team import build_post_team
from agents.search_agent import build_search_agent
from agents.transcription_agent import build_transcription_agent

from agno.team import Team
from agno.agent import Agent


@lru_cache(maxsize=1)
def get_post_team() -> Team:
    """
    Dependency para obter o Post Team.
    
    Usa cache para reutilizar a mesma instância entre requests.
    Segue boas práticas do FastAPI para dependency injection.
    
    Returns:
        Instância do Post Team (reutilizada via cache).
    """
    return build_post_team()


@lru_cache(maxsize=1)
def get_search_agent() -> Agent:
    """
    Dependency para obter o Search Agent.
    
    Usa cache para reutilizar a mesma instância entre requests.
    Segue boas práticas do FastAPI para dependency injection.
    
    Returns:
        Instância do Search Agent (reutilizada via cache).
    """
    return build_search_agent()


@lru_cache(maxsize=1)
def get_transcription_agent() -> Agent:
    """
    Dependency para obter o Transcription Agent.
    
    Usa cache para reutilizar a mesma instância entre requests.
    Segue boas práticas do FastAPI para dependency injection.
    
    Returns:
        Instância do Transcription Agent (reutilizada via cache).
    """
    return build_transcription_agent()

