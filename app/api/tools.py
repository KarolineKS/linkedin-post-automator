import logging
import os
import tempfile
import uuid
from typing import Any, Dict, Tuple

from flask import request
from flask_restx import Resource

from . import api, ns_tools
from app.api.models import (
    error_response,
    search_request,
    search_response,
    transcription_response
)
from agents.search_agent import build_search_agent

logger = logging.getLogger(__name__)


@ns_tools.route('/pesquisar')
class Pesquisar(Resource):
    @api.expect(search_request)
    @api.marshal_with(search_response, code=200)
    @api.response(400, 'Bad Request', error_response)
    @api.response(500, 'Internal Server Error', error_response)
    def post(self) -> Tuple[Dict[str, Any], int]:
        try:
            data = request.get_json() or {}
            query = data.get('query', '').strip()
            
            if not query:
                return {'success': False, 'error': 'Query não pode estar vazia'}, 400
            
            logger.info(f"Buscando informações sobre: {query}")
            search_agent = build_search_agent()
            
            search_prompt = f"Busque informações atualizadas sobre: {query}. Retorne um resumo formatado dos resultados encontrados."
            agent_response = search_agent.run(search_prompt)
            
            resultado = self._extract_content(agent_response)
            
            if resultado and "Nenhum resultado" not in resultado and "Erro" not in resultado:
                resultado_formatado = (
                    f"Baseado nas seguintes informações pesquisadas:\n\n{resultado}\n\n"
                    f"Crie um post profissional para o LinkedIn sobre: {query}"
                )
            else:
                resultado_formatado = f"Crie um post para o LinkedIn sobre: {query}"
            
            return {
                'success': True,
                'resultado': resultado_formatado,
                'query': query
            }, 200
        
        except Exception as e:
            error_msg = f'Erro ao pesquisar: {str(e)}'
            logger.error(f"Erro na pesquisa: {error_msg}", exc_info=True)
            return {'success': False, 'error': error_msg}, 500
    
    @staticmethod
    def _extract_content(response: Any) -> str:
        if hasattr(response, 'content'):
            return response.content
        elif hasattr(response, 'text'):
            return response.text
        else:
            return str(response)


@ns_tools.route('/transcrever')
class Transcrever(Resource):
    @api.marshal_with(transcription_response, code=200)
    @api.response(400, 'Bad Request', error_response)
    @api.response(500, 'Internal Server Error', error_response)
    def post(self) -> Tuple[Dict[str, Any], int]:
        try:
            if 'audio' not in request.files:
                logger.warning("Tentativa de transcrição sem arquivo 'audio'")
                return {'success': False, 'error': 'Nenhum áudio enviado'}, 400
            
            audio_file = request.files['audio']
            
            if audio_file.filename == '' or not audio_file.filename:
                logger.warning("Arquivo de áudio vazio ou sem nome")
                return {'success': False, 'error': 'Arquivo de áudio vazio'}, 400
            
            filename = audio_file.filename or 'audio'
            ext = os.path.splitext(filename)[1].lower()
            if not ext:
                ext = '.webm'
                logger.info(f"Extensão não detectada, assumindo {ext}")
            if ext not in ['.wav', '.webm', '.m4a', '.mp3', '.ogg']:
                logger.warning(f"Formato de áudio não suportado: {ext}")
                return {
                    'success': False,
                    'error': f'Formato de áudio não suportado: {ext}. Formatos aceitos: .wav, .webm, .m4a, .mp3, .ogg'
                }, 400
            
            audio_file.seek(0, os.SEEK_END)
            file_size = audio_file.tell()
            audio_file.seek(0)
            
            if file_size == 0:
                logger.warning("Arquivo de áudio vazio (0 bytes)")
                return {'success': False, 'error': 'Arquivo de áudio vazio'}, 400
            
            logger.info(f"Processando áudio: {filename}, tamanho: {file_size} bytes, extensão: {ext}")
            
            temp_path = os.path.join(
                tempfile.gettempdir(),
                f'{uuid.uuid4()}{ext}'
            )
            audio_file.save(temp_path)
            
            if not os.path.exists(temp_path) or os.path.getsize(temp_path) == 0:
                logger.error(f"Falha ao salvar arquivo temporário: {temp_path}")
                return {'success': False, 'error': 'Erro ao processar arquivo de áudio'}, 500
            
            try:
                from agents.transcription_agent import transcribe_audio_file
                
                logger.info(f"Transcrevendo áudio: {temp_path}")
                texto = transcribe_audio_file(temp_path)
                
                if isinstance(texto, str) and (texto.startswith('Erro') or texto.startswith('Não foi possível')):
                    return {'success': False, 'error': texto}, 400
                
                return {
                    'success': True,
                    'texto': texto
                }, 200
            
            finally:
                if os.path.exists(temp_path):
                    os.unlink(temp_path)
        
        except Exception as e:
            logger.error(f"Erro ao transcrever: {str(e)}", exc_info=True)
            return {'success': False, 'error': f'Erro ao transcrever: {str(e)}'}, 500
