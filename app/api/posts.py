import base64
import logging
from typing import Any, Dict, List, Tuple

from flask import request
from flask_restx import Resource

from agents.post_agent import build_post_agent
from teams.post_team import build_post_team
from . import api, ns_posts
from .models import error_response, post_request, post_response
from app.config import Config

logger = logging.getLogger(__name__)


@ns_posts.route('/gerar')
class GerarPost(Resource):
    @api.expect(post_request)
    @api.response(200, 'Success', post_response)
    @api.response(400, 'Bad Request', error_response)
    @api.response(500, 'Internal Server Error', error_response)
    def post(self) -> Tuple[Dict[str, Any], int]:
        try:
            if request.is_json:
                data = request.get_json() or {}
                tema = data.get('tema', '').strip()
                incluir_hashtags = data.get('incluir_hashtags', False)
                pesquisa_resultado = data.get('pesquisa_resultado', '').strip()
                imagens = []
            else:
                tema = request.form.get('tema', '').strip()
                incluir_hashtags = request.form.get('incluir_hashtags', 'false').lower() == 'true'
                pesquisa_resultado = request.form.get('pesquisa_resultado', '').strip()
                imagens = request.files.getlist('imagens')
            
            if not tema:
                return {'success': False, 'error': 'Tema não pode estar vazio'}, 400
            
            if pesquisa_resultado and tema and not tema.startswith('Baseado nas seguintes informações pesquisadas'):
                prompt = f"{pesquisa_resultado}\n\nTema do usuário: {tema}\n\nCrie um post profissional para o LinkedIn combinando as informações pesquisadas com o tema fornecido pelo usuário."
            elif pesquisa_resultado:
                prompt = f"{pesquisa_resultado}\n\nCrie um post profissional para o LinkedIn baseado nessas informações."
            else:
                prompt = f"Crie um post para o LinkedIn sobre: {tema}"
            
            if incluir_hashtags:
                prompt += " Inclua hashtags relevantes no final do post."
            
            # Processa imagens se houver
            if imagens:
                # Converte imagens para base64
                image_data_list = self._process_images(imagens)
                
                if not image_data_list:
                    logger.warning("Nenhuma imagem foi processada com sucesso")
                    # Fallback: apenas menciona as imagens no prompt
                    prompt += f"\n\nNota: O usuário anexou {len(imagens)} imagem(ns) para este post. Mencione isso no post quando relevante."
                    team = build_post_team()
                    response = team.run(prompt)
                else:
                    # Usa o agente diretamente para suportar imagens
                    # Cria mensagem no formato Gemini
                    parts = [{"text": prompt + f"\n\nO usuário anexou {len(imagens)} imagem(ns). Analise as imagens e crie um post profissional para o LinkedIn que incorpore o conteúdo das imagens quando relevante."}]
                    
                    # Adiciona imagens como partes inline_data (formato Gemini)
                    for img_data in image_data_list:
                        mime_type = f"image/{img_data['format']}"
                        if img_data['format'] == 'jpg':
                            mime_type = "image/jpeg"
                        parts.append({
                            "inline_data": {
                                "mime_type": mime_type,
                                "data": img_data['base64']
                            }
                        })
                    
                    # Cria mensagem no formato esperado pelo Gemini via Agno
                    messages = [
                        {
                            "role": "user",
                            "parts": parts
                        }
                    ]
                    
                    # Usa o agente diretamente (não o team) para suportar imagens
                    try:
                        logger.info(f"Enviando {len(image_data_list)} imagem(ns) para o Gemini")
                        post_agent = build_post_agent()
                        response = post_agent.run(messages)
                    except Exception as e:
                        logger.warning(f"Erro ao enviar imagens: {e}. Tentando apenas com prompt.")
                        # Fallback: apenas menciona as imagens no prompt
                        prompt += f"\n\nNota: O usuário anexou {len(imagens)} imagem(ns) para este post. Mencione isso no post quando relevante."
                        team = build_post_team()
                        response = team.run(prompt)
            else:
                team = build_post_team()
                response = team.run(prompt)
            
            post_gerado = self._extract_content(response)
            
            return {
                'success': True,
                'post': post_gerado,
                'tema': tema
            }, 200
        
        except ValueError as e:
            logger.warning(f"Erro de validação: {str(e)}")
            return {'success': False, 'error': str(e)}, 400
        except Exception as e:
            error_msg = str(e)
            logger.error(f"Erro ao gerar post: {error_msg}", exc_info=True)
            
            if "404" in error_msg or "NOT_FOUND" in error_msg:
                modelo_atual = getattr(Config, 'MODEL_ID', 'não configurado')
                return {
                    'success': False,
                    'error': (
                        f'Modelo não encontrado: {modelo_atual}. '
                        'Verifique se o MODEL_ID está correto no arquivo .env. '
                        'Modelos válidos: gemini-1.5-flash-latest, gemini-1.5-pro-latest, gemini-2.0-flash-exp'
                    )
                }, 400
            
            if "429" in error_msg or "RESOURCE_EXHAUSTED" in error_msg or "quota" in error_msg.lower() or "ModelProviderError" in error_msg:
                modelo_atual = getattr(Config, 'MODEL_ID', 'não configurado')
                return {
                    'success': False,
                    'error': (
                        'Cota da API do Gemini excedida. '
                        'Por favor, aguarde alguns minutos ou verifique sua cota em: '
                        'https://ai.dev/usage?tab=rate-limit. '
                        f'Modelo atual: {modelo_atual}.'
                    )
                }, 429
            
            return {'success': False, 'error': f'Erro ao gerar post: {error_msg[:200]}'}, 500
    
    @staticmethod
    def _process_images(imagens: List) -> List[Dict[str, str]]:
        """
        Processa imagens e converte para base64.
        
        Args:
            imagens: Lista de arquivos de imagem do Flask
            
        Returns:
            Lista de dicionários com base64 e formato das imagens
        """
        image_data_list = []
        
        for img_file in imagens:
            try:
                # Lê a imagem
                img_bytes = img_file.read()
                img_file.seek(0)  # Reset para possível uso futuro
                
                # Determina o formato
                img_format = img_file.filename.split('.')[-1].lower() if img_file.filename else 'jpeg'
                if img_format not in ['jpeg', 'jpg', 'png', 'gif', 'webp']:
                    img_format = 'jpeg'
                
                # Converte para base64
                img_base64 = base64.b64encode(img_bytes).decode('utf-8')
                
                image_data_list.append({
                    'base64': img_base64,
                    'format': img_format
                })
                
                logger.info(f"Imagem processada: {img_file.filename}, formato: {img_format}, tamanho: {len(img_bytes)} bytes")
                
            except Exception as e:
                logger.error(f"Erro ao processar imagem {img_file.filename}: {str(e)}")
                continue
        
        return image_data_list
    
    @staticmethod
    def _extract_content(response: Any) -> str:
        if hasattr(response, 'content'):
            return response.content
        elif hasattr(response, 'text'):
            return response.text
        else:
            return str(response)

