# LinkedIn Post Automator

## Objetivo do Projeto

Este projeto é um **microserviço em Python** construído com **FastAPI** e o **framework Agno**, que integra o modelo de IA **Google Gemini** para automatizar a geração de posts profissionais para o LinkedIn. Ele faz parte da **Trilha A - Assistente LLM**, entregando um assistente completo e especializado para criação e publicação de conteúdo de alto nível em redes sociais.

A grande diferença e inovação do projeto está na **arquitetura baseada em agentes**, utilizando o Agno Framework, que permite compor e orquestrar agentes inteligentes especializados e ferramentas (tools) de maneira modular e escalável. Isso garante máxima flexibilidade para incorporar diferentes capacidades, além de clareza e separação de responsabilidades.

As principais capacidades do sistema são:
- Gerar textos de posts profissionais e engajadores para LinkedIn usando LLM (Google Gemini)
- Pesquisar informações recentes na web de forma autônoma por meio de agentes com integração DuckDuckGo
- Transcrever áudios gravados pelo usuário para texto, aplicando o resultado na geração dos posts
- Incluir automaticamente hashtags relevantes ao contexto do post
- Processar imagens para incorporar nos posts, enriquecendo o conteúdo
- Sistema pronto para expansão, permitindo a inclusão de novos agentes e ferramentas

A API segue boas práticas de desenvolvimento: é bem documentada (Swagger), validada com Pydantic, possui tratamento estruturado de erros e responde sempre em JSON.

---

## 🏗️ Arquitetura baseada em Agentes — Como funciona?

O **Agno Framework** é o núcleo da nossa arquitetura: ele oferece primitives para construção de agentes inteligentes e times de agentes (teams), cada um responsável por uma habilidade específica, e a fácil integração de ferramentas externas (tools):

- **Agentes:** Cada capacidade central do sistema é encapsulada em um agente Agno:
  - **PostAgent**: responsável pela geração dos textos de post, utilizando LLM Gemini;
  - **SearchAgent**: realiza pesquisas na web e coleta informações contextuais com DuckDuckGoTools;
  - **TranscriptionAgent**: transcreve áudios recebidos para texto via reconhecimento de fala;
- **Team:** Os agentes podem ser coordenados por "teams" que orquestram as chamadas entre eles para cumprir tarefas mais complexas (ex: gerar um post a partir de um áudio e pesquisas).
- **Ferramentas (Tools):** Cada agente pode acionar ferramentas externas, como APIs de busca, transcrição, enriquecimento de texto, manipulação de imagens, agregando diferentes fontes de informação e capacidade de ação.

Essa arquitetura desacoplada facilita atualizar, trocar agentes, adicionar novos comportamentos e escalar funcionalidades sem impactar o restante da aplicação.

---

## 🚀 Instalação

### Pré-requisitos

- Python 3.9 ou superior
- [uv](https://github.com/astral-sh/uv) (gerenciador de pacotes) ou pip

### Passos de Instalação

1. **Clone o repositório** (ou navegue até o diretório do projeto)

2. **Instale as dependências**:

   Com `uv` (recomendado):
   ```bash
   uv sync
   ```

   Ou com `pip`:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure as variáveis de ambiente**:
   ```bash
   cp .env.example .env
   ```

4. **Edite o arquivo `.env`** e adicione sua chave da API:
   ```env
   GEMINI_API_KEY=sua_chave_api_aqui
   MODEL_ID=gemini-1.5-flash-latest
   PORT=8080
   SECRET_KEY=dev-secret-key-change-in-production
   ```

   > 💡 **Obtenha sua API Key gratuita**: https://aistudio.google.com/app/apikey

## 💻 Como Rodar o Servidor

Execute o seguinte comando na raiz do projeto:

```bash
uv run python main.py
```

Ou com `pip`:

```bash
python main.py
```

O servidor será iniciado e você verá as seguintes informações:

```
🚀 Servidor iniciado!
Interface: http://localhost:8080
API Docs (Swagger): http://localhost:8080/api/v1/docs
API Docs (ReDoc): http://localhost:8080/api/v1/redoc
Health: http://localhost:8080/health
```

## 🧪 Como Testar Cada Rota

### 1. Usando o arquivo `api-tests.http` (Recomendado)

O projeto inclui um arquivo `api-tests.http` com exemplos prontos para testar todos os endpoints.

**Como usar:**

1. **Instale a extensão REST Client** (se estiver usando VS Code/Cursor):
   - Abra a extensão: `Cmd+Shift+X` (Mac) ou `Ctrl+Shift+X` (Windows/Linux)
   - Procure por "REST Client" (por Huachao Mao)
   - Instale a extensão

2. **Abra o arquivo `api-tests.http`** no editor

3. **Certifique-se de que o servidor está rodando**:
   ```bash
   uv run python main.py
   ```

4. **Execute os testes**:
   - Clique no botão "Send Request" que aparece acima de cada requisição
   - Ou use `Cmd+Enter` (Mac) / `Ctrl+Enter` (Windows/Linux)
   - A resposta aparecerá em uma nova aba ao lado

**Exemplos disponíveis no arquivo:**
- ✅ Health Check
- ✅ Gerar Post (básico)
- ✅ Gerar Post (com pesquisa)
- ✅ Pesquisar Informações
- ✅ Transcrever Áudio
- ✅ Testes de Erro

**Dica:** Você pode editar os valores diretamente no arquivo antes de executar!

### 2. Documentação Interativa (Swagger UI)

A forma mais fácil de testar a API é através da documentação Swagger automática:

1. Acesse: http://localhost:8080/api/v1/docs
2. Clique em qualquer endpoint para expandir
3. Clique em "Try it out"
4. Preencha os parâmetros
5. Clique em "Execute"
6. Veja a resposta em tempo real

**Vantagem:** Você pode testar todos os endpoints diretamente no navegador sem precisar usar curl ou outras ferramentas!

### 2. Documentação Visual (ReDoc)

Para uma visualização mais limpa e focada em leitura:

1. Acesse: http://localhost:8080/api/v1/redoc
2. Navegue pelos endpoints
3. Veja os modelos de requisição e resposta de forma organizada

**Vantagem:** Interface mais limpa e profissional para documentação estática.

### 2. Health Check

Verifica se o servidor está funcionando:

```bash
curl http://localhost:8080/health
```

**Resposta esperada:**
```json
{
  "status": "ok",
  "service": "linkedin-post-automator"
}
```

### 3. Gerar Post

Gera um post profissional para LinkedIn:

```bash
curl -X POST http://localhost:8080/api/v1/posts/gerar \
  -F "tema=Importância da IA no mercado de trabalho" \
  -F "incluir_hashtags=false"
```

**Com imagens (opcional):**
```bash
curl -X POST http://localhost:8080/api/v1/posts/gerar \
  -F "tema=Importância da IA no mercado de trabalho" \
  -F "incluir_hashtags=false" \
  -F "imagens=@/caminho/para/imagem.jpg"
```

**Resposta esperada:**
```json
{
  "success": true,
  "post": "Post gerado aqui...",
  "tema": "Importância da IA no mercado de trabalho",
  "imagens": null
}
```

### 4. Pesquisar Informações

Pesquisa informações atualizadas na web:

```bash
curl -X POST http://localhost:8080/api/v1/tools/pesquisar \
  -H "Content-Type: application/json" \
  -d '{
    "query": "inteligência artificial 2024"
  }'
```

**Resposta esperada:**
```json
{
  "success": true,
  "resultado": "Baseado nas seguintes informações pesquisadas:\n\n...",
  "query": "inteligência artificial 2024"
}
```

### 5. Transcrever Áudio

Transcreve um arquivo de áudio para texto:

```bash
curl -X POST http://localhost:8080/api/v1/tools/transcrever \
  -F "audio=@seu_arquivo.wav"
```

**Formatos suportados:** `.wav`, `.webm`, `.m4a`, `.mp3`, `.ogg`

**Resposta esperada:**
```json
{
  "success": true,
  "texto": "Texto transcrito do áudio..."
}
```

### 6. Usando o arquivo de testes HTTP

Você também pode usar o arquivo `api-tests.http` incluído no projeto com extensões como REST Client (VS Code) ou IntelliJ HTTP Client.

## 📁 Estrutura do Projeto

```
linkedin-post-automator/
├── main.py                        # Entry point da aplicação
├── app/
│   ├── app.py                     # Factory da aplicação FastAPI
│   ├── config.py                  # Configurações centralizadas
│   ├── api/
│   │   ├── __init__.py            # Configuração do router da API
│   │   ├── models.py              # Modelos Pydantic (validação e documentação)
│   │   ├── posts.py               # Rotas relacionadas a posts
│   │   └── tools.py               # Rotas de ferramentas (busca, transcrição)
│   ├── templates/
│   │   └── index.html             # Interface web
│   └── static/
│       ├── css/
│       │   └── style.css          # Estilos
│       └── js/
│           └── app.js             # JavaScript da interface
├── agents/                        # Agentes Agno especializados
│   ├── __init__.py
│   ├── search_agent.py            # Agente de busca (DuckDuckGoTools)
│   ├── post_agent.py              # Agente para gerar posts
│   └── transcription_agent.py     # Agente para transcrever áudio
├── teams/                         # Times para coordenar agentes
│   └── post_team.py               # Time de geração de conteúdo
├── .env.example                   # Exemplo de variáveis de ambiente
├── pyproject.toml                 # Configuração do projeto (uv)
├── requirements.txt               # Dependências Python
├── api-tests.http                 # Arquivo de testes HTTP
└── README.md                      # Este arquivo
```

## 🔧 Configuração

### Variáveis de Ambiente

| Variável        | Descrição                             | Padrão                                |
|-----------------|--------------------------------------|---------------------------------------|
| `GEMINI_API_KEY`| Chave da API do Google Gemini        | **Obrigatório**                       |
| `MODEL_ID`      | ID do modelo Gemini a usar           | `gemini-1.5-flash-latest`             |
| `PORT`          | Porta do servidor FastAPI            | `8080`                                |
| `SECRET_KEY`    | Chave secreta da aplicação           | `dev-secret-key-change-in-production` |

### Modelos Disponíveis

O projeto utiliza a API do Google Gemini (serviço online gratuito):

- `gemini-1.5-flash-latest` (recomendado)
- `gemini-1.5-pro-latest`
- `gemini-2.0-flash-exp`
- `gemini-2.5-flash`

**Para uso com modelos locais (Ollama ou HuggingFace):**

O Agno permite adaptar os agentes para diversos backends de LLM. Este projeto está pronto para uso da Gemini, mas pode ser adaptado para modelos locais:

1. **Ollama:** Instale o Ollama e um modelo local (`ollama pull llama3`)
2. **HuggingFace:** Instale transformers e carregue um modelo localmente
3. Modifique `agents/post_agent.py` para trocar o backend do LLM

> **Nota:** A configuração atual é otimizada para uso imediato com a API do Gemini.

## 🛠️ Tecnologias Utilizadas

- **Python 3.9+** — Linguagem principal
- **FastAPI** — Framework web moderno e rápido para APIs
- **Uvicorn** — Servidor ASGI para FastAPI
- **Pydantic** — Validação de dados e geração automática de documentação
- **Agno Framework** — Arquitetura modular de agentes e times
- **Google Gemini** — LLM por API
- **DuckDuckGo Search** — Busca na web para agentes
- **Speech Recognition** — Transcrição de áudio
- **pydub** — Manipulação de áudio
- **uv** — Gerenciador de dependências Python (opcional)

## 🏗️ Detalhes da Arquitetura

### Padrões Técnicos

- ✅ **FastAPI** e async/await
- ✅ **Type Hints** e código totalmente tipado
- ✅ **Documentação automática:** Swagger/OpenAPI
- ✅ **Validação:** Pydantic
- ✅ **Tratamento de erros:** customizado e JSON
- ✅ **Factory Pattern:** app.py como factory
- ✅ **Separação de responsabilidades:** módulos/autonomia de agentes
- ✅ **Agno:** definição clara de agentes, times e tools para máxima expansibilidade e clareza de código

### Estrutura de Rotas

- `GET /` — Interface web
- `GET /health` — Health check
- `POST /api/v1/posts/gerar` — Gera posts para LinkedIn (Team com PostAgent, SearchAgent etc)
- `POST /api/v1/tools/pesquisar` — Pesquisa informações na web (SearchAgent)
- `POST /api/v1/tools/transcrever` — Transcreve áudio para texto (TranscriptionAgent)

## 📝 Exemplos de Uso

### Via Interface Web

1. Acesse http://localhost:8080
2. Digite um tema ou utilize a pesquisa de informações
3. (Opcional) Grave um áudio com instruções para o post
4. Clique em "Gerar Post"
5. Copie para o LinkedIn

### Via API (Python)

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

# Pesquisar
response = requests.post(
    'http://localhost:8080/api/v1/tools/pesquisar',
    json={'query': 'machine learning'}
)
print(response.json()['resultado'])
```

### Via API (cURL)

Veja a seção "Como Testar Cada Rota" acima.

## 🐛 Troubleshooting

### Erro: "GEMINI_API_KEY não configurada"
- Verifique se o arquivo `.env` contém a chave correta
- Assegure-se de que o arquivo está na raiz do projeto
- Reinicie o servidor após editar o `.env`

### Erro: "Porta já está em uso"
- Altere a porta em `.env`: `PORT=8081`
- Ou pare o processo conflitando:
  ```bash
  lsof -ti:8080 | xargs kill
  ```

### Erro: "429 RESOURCE_EXHAUSTED" ou "quota excedida"
- Você atingiu a cota da API. Tente `gemini-1.5-flash-latest`
- Espere alguns minutos antes de tentar novamente
- Verifique o uso em: https://ai.dev/usage?tab=rate-limit

### Erro: "Modelo não encontrado"
- Confirme o `MODEL_ID` em `.env`
- Modelos compatíveis: consulte acima

## 📚 Documentação Adicional

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Agno Framework](https://github.com/agno-ai/agno)
- [Google Gemini API](https://ai.google.dev/)
- [Pydantic Documentation](https://docs.pydantic.dev/)

## 📄 Licença

Projeto educacional — Faculdade 5º Semestre — Inteligência Artificial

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

**Desenvolvido com ❤️ utilizando FastAPI, Agno (framework de agentes) e Google Gemini**
