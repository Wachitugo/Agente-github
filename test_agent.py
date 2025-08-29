"""
Script de prueba para el Agente GitHub
Asegúrate de tener configurado tu .env con OPENAI_API_KEY
"""

import os
from dotenv import load_dotenv
from github_agent import GitHubAnalyzerAgent

def test_agent():
    # Load environment variables
    load_dotenv()
    
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        print("❌ Error: Configura OPENAI_API_KEY en .env")
        return False
    
    try:
        print("🧪 Iniciando pruebas del agente...")
        
        # Initialize agent
        agent = GitHubAnalyzerAgent(openai_api_key)
        print("✅ Agente inicializado correctamente")
        
        # Test with a small public repository
        test_repo = "https://github.com/octocat/Hello-World"
        print(f"🔄 Probando con repositorio: {test_repo}")
        
        # Load repository
        result = agent.load_repository(test_repo)
        print(f"📥 Resultado de carga: {result[:100]}...")
        
        # Test basic question
        question = "¿Qué archivos hay en este repositorio?"
        answer = agent.ask_question(question)
        print(f"❓ Pregunta: {question}")
        print(f"💡 Respuesta: {answer[:200]}...")
        
        # Test file listing
        files = agent.list_files()
        print(f"📂 Archivos: {files}")
        
        print("✅ ¡Todas las pruebas pasaron!")
        return True
        
    except Exception as e:
        print(f"❌ Error en las pruebas: {str(e)}")
        return False

if __name__ == "__main__":
    test_agent()