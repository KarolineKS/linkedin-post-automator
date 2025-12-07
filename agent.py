"""
LinkedIn Post Automator - Agente de IA com Agno e Google Gemini
"""
import os

from agno.agent import Agent
from agno.models.google import Gemini
from dotenv import load_dotenv

load_dotenv()

MODEL_ID = os.getenv("MODEL_ID")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

def build_agent(model_id: str = MODEL_ID) -> Agent:
    """
    Constrói um Agent Agno usando o modelo Gemini do Google.
    """
    model = Gemini(id=model_id, api_key=GEMINI_API_KEY)

    return Agent(
        model=model,
        markdown=True
    )


def main():
    agent = build_agent()

    messages = [
        {
            "role": "user",
            "content": "Você é um assistente especializado em criar posts para o LinkedIn. Gere conteúdo profissional, engajador e relevante. Use emojis de forma moderada.",
        },
        {
            "role": "user",
            "content": "Crie um post para o LinkedIn sobre a importância da IA no mercado de trabalho.",
        },
    ]

    agent.print_response(messages, stream=True)


if __name__ == "__main__":
    main()

