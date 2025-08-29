from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
import operator

from github_fetcher import GitHubFetcher
from code_analyzer import CodeAnalyzer


class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]
    repository_url: str
    repository_data: dict
    current_question: str
    analysis_result: str


class GitHubAnalyzerAgent:
    def __init__(self, openai_api_key: str, github_token: str = None):
        self.github_fetcher = GitHubFetcher(github_token)
        self.code_analyzer = CodeAnalyzer(openai_api_key)
        self.graph = self._build_graph()
    
    def _build_graph(self):
        """Build the LangGraph workflow"""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("fetch_repository", self.fetch_repository)
        workflow.add_node("analyze_repository", self.analyze_repository)
        workflow.add_node("answer_question", self.answer_question)
        workflow.add_node("search_code", self.search_code)
        workflow.add_node("analyze_file", self.analyze_file)
        
        # Add edges
        workflow.add_edge("fetch_repository", "analyze_repository")
        workflow.add_edge("analyze_repository", END)
        workflow.add_edge("answer_question", END)
        workflow.add_edge("search_code", END)
        workflow.add_edge("analyze_file", END)
        
        # Set entry point
        workflow.set_entry_point("fetch_repository")
        
        return workflow.compile()
    
    def fetch_repository(self, state: AgentState) -> AgentState:
        """Fetch repository from GitHub"""
        try:
            repository_url = state["repository_url"]
            print(f"Obteniendo repositorio: {repository_url}")
            
            repository_data = self.github_fetcher.fetch_repository(repository_url)
            self.code_analyzer.load_repository(repository_data)
            
            return {
                **state,
                "repository_data": repository_data,
                "analysis_result": "Repositorio obtenido exitosamente"
            }
        except Exception as e:
            return {
                **state,
                "analysis_result": f"Error al obtener repositorio: {str(e)}"
            }
    
    def analyze_repository(self, state: AgentState) -> AgentState:
        """Generate repository analysis"""
        try:
            summary = self.code_analyzer.get_repository_summary()
            return {
                **state,
                "analysis_result": summary
            }
        except Exception as e:
            return {
                **state,
                "analysis_result": f"Error en el análisis: {str(e)}"
            }
    
    def answer_question(self, state: AgentState) -> AgentState:
        """Answer question about the repository"""
        try:
            question = state["current_question"]
            answer = self.code_analyzer.answer_question(question)
            return {
                **state,
                "analysis_result": answer
            }
        except Exception as e:
            return {
                **state,
                "analysis_result": f"Error al responder: {str(e)}"
            }
    
    def search_code(self, state: AgentState) -> AgentState:
        """Search for code patterns"""
        try:
            search_term = state["current_question"]
            results = self.code_analyzer.search_code(search_term)
            return {
                **state,
                "analysis_result": results
            }
        except Exception as e:
            return {
                **state,
                "analysis_result": f"Error en búsqueda: {str(e)}"
            }
    
    def analyze_file(self, state: AgentState) -> AgentState:
        """Analyze specific file"""
        try:
            file_path = state["current_question"]
            analysis = self.code_analyzer.analyze_file(file_path)
            return {
                **state,
                "analysis_result": analysis
            }
        except Exception as e:
            return {
                **state,
                "analysis_result": f"Error al analizar archivo: {str(e)}"
            }
    
    def load_repository(self, repository_url: str) -> str:
        """Load and analyze a repository"""
        initial_state = {
            "messages": [],
            "repository_url": repository_url,
            "repository_data": {},
            "current_question": "",
            "analysis_result": ""
        }
        
        result = self.graph.invoke(initial_state)
        return result["analysis_result"]
    
    def ask_question(self, question: str) -> str:
        """Ask a question about the loaded repository"""
        if not hasattr(self.code_analyzer, 'repository_data') or not self.code_analyzer.repository_data:
            return "Por favor, carga un repositorio primero usando load_repository()"
        
        # Determine the type of question and route accordingly
        question_lower = question.lower()
        
        if "buscar" in question_lower or "search" in question_lower:
            # Extract search term
            search_term = question.replace("buscar", "").replace("search", "").strip()
            return self.code_analyzer.search_code(search_term)
        
        elif "archivo" in question_lower or "file" in question_lower:
            # Extract file path
            words = question.split()
            for word in words:
                if "." in word and "/" in word:  # Likely a file path
                    return self.code_analyzer.analyze_file(word)
            return "No se pudo identificar el archivo a analizar"
        
        elif "función" in question_lower or "function" in question_lower:
            # Extract function name
            words = question.split()
            for i, word in enumerate(words):
                if word in ["función", "function"] and i + 1 < len(words):
                    return self.code_analyzer.find_functions(words[i + 1])
            return "No se pudo identificar la función a buscar"
        
        else:
            # General question
            return self.code_analyzer.answer_question(question)
    
    def get_repository_info(self) -> dict:
        """Get information about the currently loaded repository"""
        if hasattr(self.code_analyzer, 'repository_data') and self.code_analyzer.repository_data:
            repo_data = self.code_analyzer.repository_data
            return {
                "name": repo_data.get("info", {}).get("name", "N/A"),
                "description": repo_data.get("info", {}).get("description", "N/A"),
                "language": repo_data.get("info", {}).get("language", "N/A"),
                "files_count": len(repo_data.get("files", {})),
                "files": list(repo_data.get("files", {}).keys())
            }
        return {"error": "No hay repositorio cargado"}
    
    def list_files(self) -> str:
        """List all files in the repository"""
        if hasattr(self.code_analyzer, 'repository_data') and self.code_analyzer.repository_data:
            files = list(self.code_analyzer.repository_data.get("files", {}).keys())
            if files:
                return "Archivos en el repositorio:\n" + "\n".join([f"- {f}" for f in files])
            else:
                return "No se encontraron archivos"
        return "No hay repositorio cargado"