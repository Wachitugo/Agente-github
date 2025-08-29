import os
from dotenv import load_dotenv
from github_agent import GitHubAnalyzerAgent

def main():
    # Load environment variables
    load_dotenv()
    
    # Get API keys
    openai_api_key = os.getenv("OPENAI_API_KEY")
    github_token = os.getenv("GITHUB_TOKEN")  # Optional
    
    if not openai_api_key:
        print("❌ Error: OPENAI_API_KEY no encontrada en .env")
        print("Por favor, crea un archivo .env con tu API key:")
        print("OPENAI_API_KEY=tu_api_key_aqui")
        return
    
    # Initialize the agent
    print("🤖 Inicializando Agente GitHub...")
    agent = GitHubAnalyzerAgent(openai_api_key, github_token)
    
    print("✅ Agente inicializado correctamente!")
    print("\n" + "="*60)
    print("🚀 AGENTE ANALIZADOR DE REPOSITORIOS GITHUB")
    print("="*60)
    print("\nComandos disponibles:")
    print("  • load <url>     - Cargar repositorio de GitHub")
    print("  • ask <pregunta> - Hacer pregunta sobre el código")
    print("  • search <term>  - Buscar término en el código")
    print("  • file <path>    - Analizar archivo específico")
    print("  • files          - Listar todos los archivos")
    print("  • info           - Información del repositorio")
    print("  • help           - Mostrar esta ayuda")
    print("  • exit           - Salir")
    print("="*60)
    
    repository_loaded = False
    
    while True:
        try:
            # Get user input
            command = input(f"\n{'📁' if repository_loaded else '❌'} > ").strip()
            
            if not command:
                continue
            
            # Parse command
            parts = command.split(" ", 1)
            cmd = parts[0].lower()
            args = parts[1] if len(parts) > 1 else ""
            
            if cmd == "exit":
                print("👋 ¡Hasta luego!")
                break
            
            elif cmd == "help":
                print("\n📚 Comandos disponibles:")
                print("  • load <url>     - Cargar repositorio de GitHub")
                print("  • ask <pregunta> - Hacer pregunta sobre el código")
                print("  • search <term>  - Buscar término en el código")
                print("  • file <path>    - Analizar archivo específico")
                print("  • files          - Listar todos los archivos")
                print("  • info           - Información del repositorio")
                print("  • help           - Mostrar esta ayuda")
                print("  • exit           - Salir")
            
            elif cmd == "load":
                if not args:
                    print("❌ Por favor proporciona una URL de GitHub")
                    print("Ejemplo: load https://github.com/owner/repo")
                    continue
                
                print(f"🔄 Cargando repositorio: {args}")
                result = agent.load_repository(args)
                print(f"✅ {result}")
                repository_loaded = True
            
            elif cmd == "ask":
                if not args:
                    print("❌ Por favor proporciona una pregunta")
                    print("Ejemplo: ask ¿Qué hace la función main?")
                    continue
                
                if not repository_loaded:
                    print("❌ Primero carga un repositorio con 'load <url>'")
                    continue
                
                print("🤔 Analizando...")
                result = agent.ask_question(args)
                print(f"\n💡 Respuesta:\n{result}")
            
            elif cmd == "search":
                if not args:
                    print("❌ Por favor proporciona un término de búsqueda")
                    print("Ejemplo: search import")
                    continue
                
                if not repository_loaded:
                    print("❌ Primero carga un repositorio con 'load <url>'")
                    continue
                
                print(f"🔍 Buscando: {args}")
                result = agent.ask_question(f"buscar {args}")
                print(f"\n📋 Resultados:\n{result}")
            
            elif cmd == "file":
                if not args:
                    print("❌ Por favor proporciona la ruta del archivo")
                    print("Ejemplo: file src/main.py")
                    continue
                
                if not repository_loaded:
                    print("❌ Primero carga un repositorio con 'load <url>'")
                    continue
                
                print(f"📄 Analizando archivo: {args}")
                result = agent.ask_question(f"archivo {args}")
                print(f"\n📊 Análisis:\n{result}")
            
            elif cmd == "files":
                if not repository_loaded:
                    print("❌ Primero carga un repositorio con 'load <url>'")
                    continue
                
                result = agent.list_files()
                print(f"\n📂 {result}")
            
            elif cmd == "info":
                if not repository_loaded:
                    print("❌ Primero carga un repositorio con 'load <url>'")
                    continue
                
                info = agent.get_repository_info()
                if "error" in info:
                    print(f"❌ {info['error']}")
                else:
                    print(f"\n📊 Información del Repositorio:")
                    print(f"   Nombre: {info['name']}")
                    print(f"   Descripción: {info['description']}")
                    print(f"   Lenguaje: {info['language']}")
                    print(f"   Archivos: {info['files_count']}")
            
            else:
                print(f"❌ Comando desconocido: {cmd}")
                print("Usa 'help' para ver los comandos disponibles")
        
        except KeyboardInterrupt:
            print("\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    main()