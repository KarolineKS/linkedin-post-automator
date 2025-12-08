"""
Agente especializado em transcrição de áudio usando MLXTranscribeTools do Agno.
"""
import os
import logging
import tempfile
from pathlib import Path
from typing import Optional

from agno.agent import Agent
from agno.models.google import Gemini
from agno.tools.mlx_transcribe import MLXTranscribeTools

from app.config import Config

logger = logging.getLogger(__name__)


def build_transcription_agent(model_id: Optional[str] = None) -> Agent:
    """
    Constrói um Agent Agno especializado em transcrever áudio usando MLXTranscribeTools.
    
    Args:
        model_id: ID do modelo a usar. Obrigatório.
        
    Returns:
        Agent configurado para transcrever áudio.
        
    Raises:
        ValueError: Se GEMINI_API_KEY não estiver configurada.
    """
    Config.validate()
    
    model_id = model_id or Config.MODEL_ID
    
    model = Gemini(id=model_id, api_key=Config.GEMINI_API_KEY)
    
    # Cria diretório para armazenar áudios
    # Usa diretório temporário do sistema
    audio_storage_dir = Path(tempfile.gettempdir()) / "linkedin_post_automator" / "audio"
    if not audio_storage_dir.exists():
        audio_storage_dir.mkdir(exist_ok=True, parents=True)
    
    return Agent(
        name="Transcription Agent",
        role="Transcrever arquivos de áudio para texto em português brasileiro",
        model=model,
        tools=[MLXTranscribeTools(base_dir=audio_storage_dir)],
        instructions=[
            "Você é um especialista em transcrição de áudio.",
            "Para transcrever um arquivo de áudio, use a ferramenta `transcribe` com o nome do arquivo como argumento.",
            "Você pode encontrar todos os arquivos de áudio disponíveis usando a ferramenta `read_files`.",
            "Transcreva o áudio para texto em português brasileiro.",
            "Mantenha a pontuação e formatação adequadas.",
            "Se o áudio estiver incompleto ou difícil de entender, indique isso no resultado."
        ],
        markdown=True
    )


def transcribe_audio_file(audio_path: str, model_id: Optional[str] = None) -> str:
    """
    Transcreve um arquivo de áudio usando o Transcription Agent com MLXTranscribeTools.
    
    Args:
        audio_path: Caminho para o arquivo de áudio.
        model_id: ID do modelo a usar. Se None, usa Config.MODEL_ID.
        
    Returns:
        Texto transcrito do áudio ou mensagem de erro.
    """
    try:
        # Verifica se o arquivo existe
        if not os.path.exists(audio_path):
            return f"Erro: Arquivo não encontrado: {audio_path}"
        
        # Verifica tamanho do arquivo
        file_size = os.path.getsize(audio_path)
        if file_size == 0:
            return "Erro: Arquivo de áudio vazio"
        
        logger.info(f"Transcrevendo áudio com MLXTranscribeTools: {audio_path}, tamanho: {file_size} bytes")
        
        # Cria o agente de transcrição
        agent = build_transcription_agent(model_id)
        
        # O MLXTranscribeTools precisa que o arquivo esteja no base_dir
        # Copia o arquivo para o diretório de armazenamento do agente
        audio_storage_dir = Path(tempfile.gettempdir()) / "linkedin_post_automator" / "audio"
        if not audio_storage_dir.exists():
            audio_storage_dir.mkdir(exist_ok=True, parents=True)
        
        # Copia o arquivo para o diretório de armazenamento
        import shutil
        audio_filename = os.path.basename(audio_path)
        target_path = audio_storage_dir / audio_filename
        
        # Se o arquivo já existe, remove
        if target_path.exists():
            target_path.unlink()
        
        # Copia o arquivo
        shutil.copy2(audio_path, target_path)
        
        logger.info(f"Arquivo copiado para: {target_path}")
        
        try:
            # Tenta usar o agente primeiro (com Gemini para coordenar)
            # O MLXTranscribeTools faz a transcrição localmente, o agente apenas coordena
            prompt = f"Transcreva o arquivo de áudio '{audio_filename}' para texto em português brasileiro. Use a ferramenta transcribe."
            
            try:
                response = agent.run(prompt)
                texto = _extract_content(response)
                logger.info(f"Transcrição concluída via agente: {len(texto)} caracteres")
                return texto
            except Exception as e:
                error_msg = str(e)
                # Se for erro de quota ou do modelo, tenta usar diretamente o MLXTranscribeTools
                if any(keyword in error_msg for keyword in ["429", "RESOURCE_EXHAUSTED", "quota", "ModelProviderError"]):
                    logger.warning(f"Erro do modelo ({error_msg[:100]}), tentando transcrição direta com MLX")
                    return _transcribe_direct_with_mlx(target_path, audio_filename, audio_storage_dir)
                # Re-lança outros erros
                raise
        finally:
            # Remove o arquivo do diretório de armazenamento após transcrição
            if target_path.exists():
                try:
                    target_path.unlink()
                    logger.info(f"Arquivo temporário removido: {target_path}")
                except Exception as e:
                    logger.warning(f"Erro ao remover arquivo temporário: {e}")
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Erro ao transcrever: {error_msg}", exc_info=True)
        return f"Erro ao transcrever: {error_msg}"


def _transcribe_direct_with_mlx(audio_path: Path, audio_filename: str, audio_storage_dir: Path) -> str:
    """
    Transcreve diretamente usando MLXTranscribeTools sem passar pelo agente.
    
    Args:
        audio_path: Caminho completo do arquivo.
        audio_filename: Nome do arquivo.
        audio_storage_dir: Diretório de armazenamento.
        
    Returns:
        Texto transcrito.
    """
    try:
        from agno.tools.mlx_transcribe import MLXTranscribeTools
        
        # Usa o MLXTranscribeTools diretamente (transcrição local, sem Gemini)
        logger.info("Usando MLXTranscribeTools diretamente (sem agente)")
        tools = MLXTranscribeTools(base_dir=audio_storage_dir)
        
        # Transcreve diretamente
        resultado = tools.transcribe(audio_filename)
        
        if isinstance(resultado, dict) and 'text' in resultado:
            texto = resultado['text']
        elif isinstance(resultado, str):
            texto = resultado
        else:
            texto = str(resultado)
        
        logger.info(f"Transcrição direta concluída: {len(texto)} caracteres")
        return texto
    except Exception as e:
        logger.error(f"Erro na transcrição direta: {e}", exc_info=True)
        return f"Erro ao transcrever diretamente: {str(e)}"


def _extract_content(response) -> str:
    """
    Extrai o conteúdo da resposta do agente.
    
    Args:
        response: Resposta do agente Agno.
        
    Returns:
        Conteúdo extraído como string.
    """
    if hasattr(response, 'content'):
        return response.content
    elif hasattr(response, 'text'):
        return response.text
    else:
        return str(response)
