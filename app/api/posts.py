"""
Rotas relacionadas a posts do LinkedIn.
"""
import base64
import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from .dependencies import get_post_team
from .models import PostRequest, PostResponse, ErrorResponse
from app.config import Config
from agno.team import Team

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/posts", tags=["Posts"])


@router.post(
    "/gerar",
    response_model=PostResponse,
    responses={
        400: {"model": ErrorResponse},
        429: {"model": ErrorResponse},
        500: {"model": ErrorResponse}
    },
    summary="Gerar post para LinkedIn",
    description="Gera um post profissional para LinkedIn baseado em um tema fornecido. Aceita imagens opcionais."
)
async def gerar_post(
    tema: str = Form(...),
    incluir_hashtags: str = Form(default="false"),
    pesquisa_resultado: Optional[str] = Form(default=None),
    imagens: Optional[List[UploadFile]] = File(default=None),
    team: Team = Depends(get_post_team)
) -> PostResponse:
    """
    Gera um post para LinkedIn.
    
    Aceita dados via multipart/form-data.
    Se imagens forem enviadas, elas serão retornadas em base64 para exibição.
    """
    try:
        # Converte incluir_hashtags de string para boolean
        incluir_hashtags_bool = incluir_hashtags.lower() in ('true', '1', 'yes', 'on')
        
        # Validação
        if not tema or not tema.strip():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Tema não pode estar vazio"
            )
        
        tema = tema.strip()
        
        # Constrói o prompt
        if pesquisa_resultado:
            pesquisa_resultado = pesquisa_resultado.strip()
            if not pesquisa_resultado:
                pesquisa_resultado = None
        
        if pesquisa_resultado and tema and not tema.startswith('Baseado nas seguintes informações pesquisadas'):
            prompt = f"{pesquisa_resultado}\n\nTema do usuário: {tema}\n\nCrie um post profissional para o LinkedIn combinando as informações pesquisadas com o tema fornecido pelo usuário. Retorne APENAS o texto do post, sem títulos, sem seções, sem estrutura explicativa. Apenas o conteúdo que será publicado diretamente no LinkedIn."
        elif pesquisa_resultado:
            prompt = f"{pesquisa_resultado}\n\nCrie um post profissional para o LinkedIn baseado nessas informações. Retorne APENAS o texto do post, sem títulos, sem seções, sem estrutura explicativa. Apenas o conteúdo que será publicado diretamente no LinkedIn."
        else:
            prompt = f"Crie um post para o LinkedIn sobre: {tema}. Retorne APENAS o texto do post, sem títulos, sem seções, sem estrutura explicativa. Apenas o conteúdo que será publicado diretamente no LinkedIn."
        
        if incluir_hashtags_bool:
            prompt += " Inclua hashtags relevantes no final do post."
        
        # Gera o post usando o team (injetado via dependency)
        response = team.run(prompt)
        
        post_gerado = _extract_content(response)
        
        # Processa imagens se houver (apenas para retornar em base64, não envia ao Gemini)
        imagens_base64 = None
        if imagens:
            imagens_base64 = await _process_images_to_base64(imagens)
        
        return PostResponse(
            success=True,
            post=post_gerado,
            tema=tema,
            imagens=imagens_base64
        )
    
    except HTTPException:
        raise
    except ValueError as e:
        logger.warning(f"Erro de validação: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Erro ao gerar post: {error_msg}", exc_info=True)
        
        if "404" in error_msg or "NOT_FOUND" in error_msg:
            modelo_atual = getattr(Config, 'MODEL_ID', 'não configurado')
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=(
                    f'Modelo não encontrado: {modelo_atual}. '
                    'Verifique se o MODEL_ID está correto no arquivo .env. '
                    'Modelos válidos: gemini-1.5-flash-latest, gemini-1.5-pro-latest, gemini-2.0-flash-exp'
                )
            )
        
        if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower() or "ModelProviderError" in error_msg:
            modelo_atual = getattr(Config, 'MODEL_ID', 'não configurado')
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=(
                    'Cota da API do Gemini excedida. '
                    'Por favor, aguarde alguns minutos ou verifique sua cota em: '
                    'https://ai.dev/usage?tab=rate-limit. '
                    f'Modelo atual: {modelo_atual}.'
                )
            )
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f'Erro ao gerar post: {error_msg[:200]}'
        )


def _extract_content(response) -> str:
    """Extrai o conteúdo da resposta do agente e limpa estruturas explicativas."""
    content = ""
    if hasattr(response, 'content'):
        content = response.content
    elif hasattr(response, 'text'):
        content = response.text
    else:
        content = str(response)
    
    # Limpa estruturas explicativas comuns
    content = _clean_post_content(content)
    
    return content


def _clean_post_content(content: str) -> str:
    """
    Remove estruturas explicativas do post, deixando apenas o texto do post.
    
    Remove:
    - Títulos como "Título/Gancho:", "Corpo do Post:", etc.
    - Seções como "---", "**Título:**", etc.
    - Textos explicativos sobre o post
    """
    if not content:
        return content
    
    lines = content.split('\n')
    cleaned_lines = []
    skip_until_content = True
    
    for line in lines:
        line_stripped = line.strip().lower()
        
        # Detecta início de estrutura explicativa
        if any(phrase in line_stripped for phrase in [
            'aqui está um post',
            'título/gancho',
            'corpo do post',
            'chamada para ação',
            'interpretado de forma',
            'estrutura do post',
            'post para o linkedin sobre'
        ]):
            skip_until_content = True
            continue
        
        # Pula separadores markdown no início
        if skip_until_content and (line_stripped == '---' or line_stripped.startswith('---')):
            continue
        
        # Remove linhas que são títulos markdown (começam com ** e terminam com :**)
        if line.strip().startswith('**') and line.strip().endswith(':**'):
            skip_until_content = True
            continue
        
        # Se encontrou conteúdo real, para de pular
        if line_stripped and not line_stripped.startswith('**') and ':' not in line_stripped[-3:]:
            skip_until_content = False
        
        # Se ainda está na fase de pular, continua
        if skip_until_content:
            continue
        
        cleaned_lines.append(line)
    
    result = '\n'.join(cleaned_lines).strip()
    
    # Remove múltiplas linhas vazias consecutivas
    while '\n\n\n' in result:
        result = result.replace('\n\n\n', '\n\n')
    
    # Remove linhas vazias no início e fim
    result = result.strip()
    
    return result


async def _process_images_to_base64(imagens: List[UploadFile]) -> List[str]:
    """
    Processa imagens e converte para base64.
    
    Args:
        imagens: Lista de arquivos de imagem do FastAPI
        
    Returns:
        Lista de strings base64 com prefixo data:image
    """
    imagens_base64 = []
    
    for img_file in imagens:
        try:
            # Lê a imagem
            img_bytes = await img_file.read()
            
            # Determina o formato
            img_format = img_file.filename.split('.')[-1].lower() if img_file.filename else 'jpeg'
            if img_format not in ['jpeg', 'jpg', 'png', 'gif', 'webp']:
                img_format = 'jpeg'
            
            # Converte para base64
            img_base64 = base64.b64encode(img_bytes).decode('utf-8')
            
            # Cria data URL
            mime_type = f"image/{img_format}"
            if img_format == 'jpg':
                mime_type = "image/jpeg"
            
            data_url = f"data:{mime_type};base64,{img_base64}"
            imagens_base64.append(data_url)
            
            logger.info(f"Imagem processada: {img_file.filename}, formato: {img_format}, tamanho: {len(img_bytes)} bytes")
        
        except Exception as e:
            logger.error(f"Erro ao processar imagem {img_file.filename}: {str(e)}")
            continue
    
    return imagens_base64
