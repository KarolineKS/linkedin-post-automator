"""
Modelos Swagger para documentação da API.
"""
from flask_restx import fields

from api import api

# Modelo de erro comum
error_response = api.model('ErrorResponse', {
    'success': fields.Boolean(description='Indica se a operação foi bem-sucedida'),
    'error': fields.String(description='Mensagem de erro')
})

# Modelos de Posts
post_request = api.model('PostRequest', {
    'tema': fields.String(
        required=True,
        description='Tema ou descrição do post',
        example='Importância da IA no mercado de trabalho'
    ),
    'incluir_hashtags': fields.Boolean(
        default=False,
        description='Incluir hashtags relevantes no final do post'
    ),
    'pesquisa_resultado': fields.String(
        required=False,
        description='Resultado de pesquisa para usar como contexto (opcional)',
        example='Baseado nas seguintes informações pesquisadas...'
    )
})

post_response = api.model('PostResponse', {
    'success': fields.Boolean(description='Indica se a operação foi bem-sucedida'),
    'post': fields.String(description='Post gerado'),
    'tema': fields.String(description='Tema utilizado')
})

# Modelos de Tools
search_request = api.model('SearchRequest', {
    'query': fields.String(
        required=True,
        description='Termo de busca',
        example='desafio liga jovem'
    )
})

search_response = api.model('SearchResponse', {
    'success': fields.Boolean(description='Indica se a operação foi bem-sucedida'),
    'resultado': fields.String(description='Resultado da busca formatado'),
    'query': fields.String(description='Query utilizada')
})

transcription_response = api.model('TranscriptionResponse', {
    'success': fields.Boolean(description='Indica se a operação foi bem-sucedida'),
    'texto': fields.String(description='Texto transcrito do áudio')
})

