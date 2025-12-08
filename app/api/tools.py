"""
Rotas de ferramentas auxiliares (busca e transcrição).
"""
import logging
import os
import tempfile
import uuid
from typing import Optional

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status

from .models import (
    SearchRequest,
    SearchResponse,
    TranscriptionResponse,
    ErrorResponse
)
from .dependencies import get_search_agent
from agno.agent import Agent

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tools", tags=["Tools"])


@router.post(
    "/pesquisar",
    response_model=SearchResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Pesquisar informações na web",
    description="Busca informações atualizadas usando DuckDuckGo"
)
async def pesquisar(
    request: SearchRequest,
    search_agent: Agent = Depends(get_search_agent)
) -> SearchResponse:
    """
    Pesquisa informações na web usando DuckDuckGo.
    """
    try:
        query = request.query.strip()
        
        if not query:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Query não pode estar vazia"
            )
        
        logger.info(f"Buscando informações sobre: {query}")
        
        search_prompt = f"Busque informações atualizadas sobre: {query}. Retorne um resumo formatado dos resultados encontrados."
        agent_response = search_agent.run(search_prompt)
        
        resultado = _extract_content(agent_response)
        
        if resultado and "Nenhum resultado" not in resultado and "Erro" not in resultado:
            resultado_formatado = (
                f"Baseado nas seguintes informações pesquisadas:\n\n{resultado}\n\n"
                f"Crie um post profissional para o LinkedIn sobre: {query}"
            )
        else:
            resultado_formatado = f"Crie um post para o LinkedIn sobre: {query}"
        
        return SearchResponse(
            success=True,
            resultado=resultado_formatado,
            query=query
        )
    
    except HTTPException:
        raise
    except Exception as e:
        error_msg = f'Erro ao pesquisar: {str(e)}'
        logger.error(f"Erro na pesquisa: {error_msg}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=error_msg
        )


@router.post(
    "/transcrever",
    response_model=TranscriptionResponse,
    responses={
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Transcrever áudio para texto",
    description="Converte arquivos de áudio em texto usando reconhecimento de voz"
)
async def transcrever(
    audio: UploadFile = File(..., description="Arquivo de áudio para transcrever")
) -> TranscriptionResponse:
    """
    Transcreve um arquivo de áudio para texto.
    
    Formatos suportados: .wav, .webm, .m4a, .mp3, .ogg
    """
    try:
        if not audio.filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arquivo de áudio vazio ou sem nome"
            )
        
        filename = audio.filename
        ext = os.path.splitext(filename)[1].lower()
        
        if not ext:
            ext = '.webm'
            logger.info(f"Extensão não detectada, assumindo {ext}")
        
        if ext not in ['.wav', '.webm', '.m4a', '.mp3', '.ogg']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f'Formato de áudio não suportado: {ext}. Formatos aceitos: .wav, .webm, .m4a, .mp3, .ogg'
            )
        
        # Lê o arquivo
        audio_bytes = await audio.read()
        
        if len(audio_bytes) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Arquivo de áudio vazio"
            )
        
        logger.info(f"Processando áudio: {filename}, tamanho: {len(audio_bytes)} bytes, extensão: {ext}")
        
        # Salva em arquivo temporário
        temp_path = os.path.join(
            tempfile.gettempdir(),
            f'{uuid.uuid4()}{ext}'
        )
        
        with open(temp_path, 'wb') as f:
            f.write(audio_bytes)
        
        if not os.path.exists(temp_path) or os.path.getsize(temp_path) == 0:
            logger.error(f"Falha ao salvar arquivo temporário: {temp_path}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Erro ao processar arquivo de áudio"
            )
        
        try:
            from agents.transcription_agent import transcribe_audio_file
            
            logger.info(f"Transcrevendo áudio: {temp_path}")
            texto = transcribe_audio_file(temp_path)
            
            if isinstance(texto, str) and (texto.startswith('Erro') or texto.startswith('Não foi possível')):
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=texto
                )
            
            return TranscriptionResponse(
                success=True,
                texto=texto
            )
        
        finally:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao transcrever: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f'Erro ao transcrever: {str(e)}'
        )


def _extract_content(response) -> str:
    """Extrai o conteúdo da resposta do agente."""
    if hasattr(response, 'content'):
        return response.content
    elif hasattr(response, 'text'):
        return response.text
    else:
        return str(response)
