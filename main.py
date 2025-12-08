"""
Entry point da aplicação LinkedIn Post Automator.

Este é o único arquivo que deve ser executado diretamente.
"""
import sys
import uvicorn

from app.app import create_app
from app.config import Config


def main():
    """Função principal que inicia o servidor."""
    # Valida configurações antes de iniciar
    try:
        Config.validate()
    except ValueError as e:
        print(f"\nErro de configuração: {e}\n")
        sys.exit(1)
    
    app = create_app()
    port = Config.PORT
    
    print(f"\n🚀 Servidor iniciado!")
    print(f"Interface: http://localhost:{port}")
    print(f"API Docs (Swagger): http://localhost:{port}/api/v1/docs")
    print(f"API Docs (ReDoc): http://localhost:{port}/api/v1/redoc")
    print(f"Health: http://localhost:{port}/health")
    print(f"Pressione Ctrl+C para parar\n")
    
    try:
        uvicorn.run(
            app,
            host="0.0.0.0",
            port=port,
            log_level="info"
        )
    except KeyboardInterrupt:
        print("\n\n👋 Servidor encerrado pelo usuário.\n")
        sys.exit(0)
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"\nPorta {port} já está em uso!")
            print(f"Tente usar outra porta: PORT=8081 uv run python main.py\n")
            sys.exit(1)
        else:
            raise


if __name__ == "__main__":
    main()
