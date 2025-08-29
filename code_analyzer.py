from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from typing import Dict, List, Optional
import json

class CodeAnalyzer:
    def __init__(self, openai_api_key: str, model: str = "gpt-4"):
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model=model,
            temperature=0.1
        )
        self.repository_data = None
    
    def load_repository(self, repository_data: Dict):
        """Load repository data for analysis"""
        self.repository_data = repository_data
    
    def get_repository_summary(self) -> str:
        """Generate a summary of the repository"""
        if not self.repository_data:
            return "No hay repositorio cargado"
        
        files = self.repository_data.get("files", {})
        info = self.repository_data.get("info", {})
        
        file_list = "\n".join([f"- {path}" for path in files.keys()])
        
        system_message = SystemMessage(content="""
        Eres un experto en análisis de código. Tu trabajo es analizar repositorios de GitHub 
        y proporcionar resúmenes claros y útiles del código.
        """)
        
        human_message = HumanMessage(content=f"""
        Analiza este repositorio de GitHub y proporciona un resumen:
        
        Información del repositorio:
        - Nombre: {info.get('name', 'N/A')}
        - Descripción: {info.get('description', 'N/A')}
        - Lenguaje principal: {info.get('language', 'N/A')}
        
        Archivos en el repositorio:
        {file_list}
        
        Por favor proporciona:
        1. Propósito principal del proyecto
        2. Tecnologías utilizadas
        3. Estructura del proyecto
        4. Puntos clave del código
        """)
        
        response = self.llm.invoke([system_message, human_message])
        return response.content
    
    def analyze_file(self, file_path: str) -> str:
        """Analyze a specific file"""
        if not self.repository_data or file_path not in self.repository_data.get("files", {}):
            return f"Archivo {file_path} no encontrado en el repositorio"
        
        file_content = self.repository_data["files"][file_path]
        
        system_message = SystemMessage(content="""
        Eres un experto en análisis de código. Analiza el archivo proporcionado y 
        explica su funcionalidad, estructura y propósito de manera clara y concisa.
        """)
        
        human_message = HumanMessage(content=f"""
        Analiza este archivo: {file_path}
        
        Contenido:
        ```
        {file_content}
        ```
        
        Por favor proporciona:
        1. Propósito del archivo
        2. Funciones/clases principales
        3. Dependencias importantes
        4. Puntos clave del código
        """)
        
        response = self.llm.invoke([system_message, human_message])
        return response.content
    
    def answer_question(self, question: str, context_files: Optional[List[str]] = None) -> str:
        """Answer a question about the repository"""
        if not self.repository_data:
            return "No hay repositorio cargado"
        
        files = self.repository_data.get("files", {})
        
        # If specific files are requested, use only those
        if context_files:
            relevant_files = {path: content for path, content in files.items() 
                            if any(ctx in path for ctx in context_files)}
        else:
            # Use all files (limit to first 10 to avoid token limits)
            relevant_files = dict(list(files.items())[:10])
        
        # Create context from relevant files
        context = ""
        for path, content in relevant_files.items():
            context += f"\n--- {path} ---\n{content[:2000]}...\n"  # Limit content
        
        system_message = SystemMessage(content="""
        Eres un experto desarrollador que puede analizar código y responder preguntas sobre él.
        Tienes acceso al código de un repositorio de GitHub y puedes responder preguntas
        específicas sobre su funcionamiento, estructura y implementación.
        
        Cuando respondas:
        - Sé específico y preciso
        - Cita archivos y líneas cuando sea relevante
        - Explica el contexto si es necesario
        - Si no tienes información suficiente, dilo claramente
        """)
        
        human_message = HumanMessage(content=f"""
        Pregunta: {question}
        
        Contexto del repositorio:
        {context}
        
        Por favor responde la pregunta basándote en el código proporcionado.
        """)
        
        response = self.llm.invoke([system_message, human_message])
        return response.content
    
    def find_functions(self, function_name: str) -> str:
        """Find functions with a specific name"""
        if not self.repository_data:
            return "No hay repositorio cargado"
        
        files = self.repository_data.get("files", {})
        matches = []
        
        for file_path, content in files.items():
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if f"def {function_name}" in line or f"function {function_name}" in line:
                    matches.append(f"{file_path}:{i+1} - {line.strip()}")
        
        if not matches:
            return f"No se encontraron funciones con el nombre '{function_name}'"
        
        return "Funciones encontradas:\n" + "\n".join(matches)
    
    def search_code(self, search_term: str) -> str:
        """Search for a specific term in the code"""
        if not self.repository_data:
            return "No hay repositorio cargado"
        
        files = self.repository_data.get("files", {})
        matches = []
        
        for file_path, content in files.items():
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if search_term.lower() in line.lower():
                    matches.append(f"{file_path}:{i+1} - {line.strip()}")
        
        if not matches:
            return f"No se encontraron coincidencias para '{search_term}'"
        
        # Limit to first 20 matches
        if len(matches) > 20:
            matches = matches[:20]
            matches.append("... (más resultados encontrados)")
        
        return "Coincidencias encontradas:\n" + "\n".join(matches)