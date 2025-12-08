"""
Modelos Pydantic para validação e documentação da API FastAPI.
"""
from typing import Optional
from pydantic import BaseModel, Field


# Modelos de Posts
class PostRequest(BaseModel):
    """Modelo de requisição para gerar post"""
    tema: str = Field(..., description="Tema ou descrição do post", example="Importância da IA no mercado de trabalho")
    incluir_hashtags: bool = Field(default=False, description="Incluir hashtags relevantes no final do post")
    pesquisa_resultado: Optional[str] = Field(default=None, description="Resultado de pesquisa para usar como contexto (opcional)", example="Baseado nas seguintes informações pesquisadas...")

    class Config:
        json_schema_extra = {
            "example": {
                "tema": "Importância da IA no mercado de trabalho",
                "incluir_hashtags": True,
                "pesquisa_resultado": None
            }
        }


class PostResponse(BaseModel):
    """Modelo de resposta para post gerado"""
    success: bool = Field(..., description="Indica se a operação foi bem-sucedida")
    post: str = Field(..., description="Post gerado")
    tema: str = Field(..., description="Tema utilizado")
    imagens: Optional[list[str]] = Field(default=None, description="Lista de imagens em base64 (se houver)")


# Modelos de Tools
class SearchRequest(BaseModel):
    """Modelo de requisição para busca"""
    query: str = Field(..., description="Termo de busca", example="desafio liga jovem")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "desafio liga jovem"
            }
        }


class SearchResponse(BaseModel):
    """Modelo de resposta para busca"""
    success: bool = Field(..., description="Indica se a operação foi bem-sucedida")
    resultado: str = Field(..., description="Resultado da busca formatado")
    query: str = Field(..., description="Query utilizada")


class TranscriptionResponse(BaseModel):
    """Modelo de resposta para transcrição"""
    success: bool = Field(..., description="Indica se a operação foi bem-sucedida")
    texto: str = Field(..., description="Texto transcrito do áudio")


# Modelo de erro comum
class ErrorResponse(BaseModel):
    """Modelo de resposta de erro"""
    success: bool = Field(..., description="Indica se a operação foi bem-sucedida")
    error: str = Field(..., description="Mensagem de erro")
