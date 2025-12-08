# LinkedIn Post Automator

Automação inteligente de posts para LinkedIn usando **Agno Framework** e **Google Gemini**. Gere posts profissionais, pesquise informações atualizadas e transcreva áudio para texto.

## 🎯 Funcionalidades

- ✨ **Geração de Posts**: Crie posts profissionais e engajadores para LinkedIn
- 🔍 **Busca Inteligente**: Integração com DuckDuckGo para informações atualizadas
- 🎤 **Transcrição de Áudio**: Converta gravações de voz em texto para gerar posts
- 📱 **Interface Web**: Interface moderna e minimalista
- 📚 **API REST**: API completa com documentação Swagger
- 🏷️ **Hashtags Automáticas**: Geração opcional de hashtags relevantes

## 🚀 Instalação

### Pré-requisitos

- Python 3.9 ou superior
- [uv](https://github.com/astral-sh/uv) (gerenciador de pacotes)

### Passos

1. **Clone o repositório** (ou navegue até o diretório do projeto)

2. **Instale as dependências**:
   ```bash
   uv sync
   ```

3. **Configure as variáveis de ambiente**:
   ```bash
   cp .env.example .env
   ```

4. **Edite o arquivo `.env`** e adicione sua chave da API:
   ```env
   GEMINI_API_KEY=sua_chave_api_aqui
   MODEL_ID=gemini-1.5-flash
   PORT=8080
   SECRET_KEY=dev-secret-key-change-in-production
   ```

   > 💡 **Obtenha sua API Key**: https://aistudio.google.com/app/apikey

## 💻 Uso

### Interface Web

Inicie o servidor:
```bash
uv run python main.py
```

Acesse:
- **Interface Web**: http://localhost:8080
- **API Docs (Swagger)**: http://localhost:8080/api/v1/docs
- **Health Check**: http://localhost:8080/health

### API REST

A API está totalmente documentada com Swagger. Acesse `/api/v1/docs` para ver todos os endpoints disponíveis e testá-los diretamente no navegador.

#### Endpoints Principais

##### Gerar Post
```http
POST /api/v1/posts/gerar
Content-Type: application/json

{
  "tema": "Importância da IA no mercado de trabalho",
  "incluir_hashtags": true
}
```

**Resposta:**
```json
{
  "success": true,
  "post": "Post gerado aqui...",
  "tema": "Importância da IA no mercado de trabalho"
}
```

##### Pesquisar
```http
POST /api/v1/tools/pesquisar
Content-Type: application/json

{
  "query": "desafio liga jovem"
}
```

**Resposta:**
```json
{
  "success": true,
  "resultado": "Resultado formatado da busca...",
  "query": "desafio liga jovem"
}
```

##### Transcrever Áudio
```http
POST /api/v1/tools/transcrever
Content-Type: multipart/form-data

audio: [arquivo de áudio]
```

**Formatos suportados:** `.wav`, `.webm`, `.m4a`, `.mp3`, `.ogg`

**Resposta:**
```json
{
  "success": true,
  "texto": "Texto transcrito do áudio..."
}
```

## 📁 Estrutura do Projeto

```
linkedin-post-automator/
├── main.py                 # Entry point da aplicação
├── app.py                  # Factory da aplicação Flask
├── config.py               # Configurações centralizadas
│
├── agents/                  # Agentes Agno especializados
│   ├── __init__.py
│   ├── search_agent.py     # Agente de busca (DuckDuckGoTools)
│   ├── post_agent.py       # Agente para gerar posts
│   ├── transcription_agent.py  # Agente para transcrever áudio
│   └── team.py             # Team para coordenar agentes
│
├── api/                    # API REST organizada
│   ├── __init__.py         # Configuração do API e namespaces
│   ├── models.py           # Modelos Swagger (documentação)
│   ├── posts.py            # Rotas relacionadas a posts
│   └── tools.py            # Rotas de ferramentas (busca, transcrição)
│
├── templates/              # Templates HTML
│   └── index.html          # Interface web
│
├── static/                 # Arquivos estáticos
│   ├── css/
│   │   └── style.css       # Estilos
│   └── js/
│       └── app.js          # JavaScript da interface
│
├── .env.example            # Exemplo de variáveis de ambiente
├── pyproject.toml          # Configuração do projeto (uv)
├── requirements.txt        # Dependências Python
└── README.md               # Este arquivo
```

## 🔧 Configuração

### Variáveis de Ambiente

| Variável | Descrição | Padrão |
|----------|-----------|--------|
| `GEMINI_API_KEY` | Chave da API do Google Gemini | **Obrigatório** |
| `MODEL_ID` | ID do modelo Gemini a usar | `gemini-1.5-flash` |
| `PORT` | Porta do servidor Flask | `8080` |
| `SECRET_KEY` | Chave secreta do Flask | `dev-secret-key-change-in-production` |

### Modelos Disponíveis

- `gemini-1.5-flash` (recomendado - mais rápido e com boa cota gratuita)
- `gemini-1.5-pro` (mais poderoso, mas com cota menor)
- `gemini-2.0-flash-exp` (experimental)

## 🛠️ Tecnologias

- **Python 3.9+** - Linguagem principal
- **Agno Framework** - Framework para criação de agentes de IA
- **Google Gemini** - Modelo de linguagem (LLM)
- **Flask** - Framework web
- **Flask-RESTX** - Extensão para APIs REST com Swagger
- **DuckDuckGo Search** - Busca na web
- **Speech Recognition** - Transcrição de áudio
- **pydub** - Manipulação de áudio
- **uv** - Gerenciador de pacotes Python

## 🏗️ Arquitetura

O projeto segue uma arquitetura modular e organizada:

- **Factory Pattern**: `app.py` usa factory function para criar a aplicação
- **Separação de Responsabilidades**: Cada módulo tem uma responsabilidade única
- **API Organizada**: Rotas separadas por funcionalidade (`posts`, `tools`)
- **Type Hints**: Código totalmente tipado para melhor manutenibilidade
- **Documentação**: Swagger automático para todas as rotas

## 📝 Exemplos de Uso

### Via Interface Web

1. Acesse http://localhost:8080
2. Digite um tema ou use a busca para pesquisar informações
3. Opcionalmente, grave um áudio descrevendo o post
4. Clique em "Gerar Post"
5. Copie o resultado formatado para o LinkedIn

### Via API (cURL)

```bash
# Gerar post
curl -X POST http://localhost:8080/api/v1/posts/gerar \
  -H "Content-Type: application/json" \
  -d '{"tema": "Inteligência Artificial", "incluir_hashtags": true}'

# Pesquisar
curl -X POST http://localhost:8080/api/v1/tools/pesquisar \
  -H "Content-Type: application/json" \
  -d '{"query": "machine learning"}'

# Transcrever áudio
curl -X POST http://localhost:8080/api/v1/tools/transcrever \
  -F "audio=@audio.wav"
```

### Via Python

```python
import requests

# Gerar post
response = requests.post(
    'http://localhost:8080/api/v1/posts/gerar',
    json={
        'tema': 'Futuro da IA',
        'incluir_hashtags': True
    }
)
print(response.json()['post'])
```

## 🐛 Troubleshooting

### Erro: "GEMINI_API_KEY não configurada"
- Verifique se o arquivo `.env` existe e contém a chave
- Certifique-se de que o arquivo está na raiz do projeto

### Erro: "Porta já está em uso"
- Altere a porta no `.env`: `PORT=8081`
- Ou pare o processo que está usando a porta

### Erro: "429 RESOURCE_EXHAUSTED"
- Você atingiu a cota do modelo. Tente usar `gemini-1.5-flash`
- Aguarde alguns minutos antes de tentar novamente

## 📚 Documentação Adicional

- [Agno Framework](https://github.com/agno-ai/agno)
- [Google Gemini API](https://ai.google.dev/)
- [Flask Documentation](https://flask.palletsprojects.com/)
- [Flask-RESTX Documentation](https://flask-restx.readthedocs.io/)

## 📄 Licença

Projeto educacional - Faculdade 5º Semestre - Inteligência Artificial

## 👨‍💻 Desenvolvimento

### Instalar dependências de desenvolvimento

```bash
uv sync --extra dev
```

### Formatação e Linting

```bash
# Formatação (Black)
uv run black .

# Linting (Ruff)
uv run ruff check .
```

---

**Desenvolvido com ❤️ usando Agno e Google Gemini**
