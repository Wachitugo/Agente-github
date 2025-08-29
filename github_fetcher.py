import os
import requests
from typing import Dict, List, Optional
from urllib.parse import urlparse
import base64

class GitHubFetcher:
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token
        self.base_url = "https://api.github.com"
        self.headers = {"Accept": "application/vnd.github.v3+json"}
        
        if github_token:
            self.headers["Authorization"] = f"token {github_token}"
    
    def parse_github_url(self, github_url: str) -> Dict[str, str]:
        """Parse GitHub URL to extract owner and repo name"""
        parsed = urlparse(github_url)
        path_parts = parsed.path.strip('/').split('/')
        
        if len(path_parts) < 2:
            raise ValueError("URL inválida. Debe ser: https://github.com/owner/repo")
        
        return {
            "owner": path_parts[0],
            "repo": path_parts[1]
        }
    
    def get_repository_info(self, owner: str, repo: str) -> Dict:
        """Get basic repository information"""
        url = f"{self.base_url}/repos/{owner}/{repo}"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            raise Exception(f"Error al obtener información del repositorio: {response.status_code}")
        
        return response.json()
    
    def get_repository_tree(self, owner: str, repo: str, branch: str = "main") -> List[Dict]:
        """Get repository file tree"""
        url = f"{self.base_url}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            # Try master branch if main doesn't exist
            url = f"{self.base_url}/repos/{owner}/{repo}/git/trees/master?recursive=1"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code != 200:
                raise Exception(f"Error al obtener árbol del repositorio: {response.status_code}")
        
        return response.json().get("tree", [])
    
    def get_file_content(self, owner: str, repo: str, file_path: str, branch: str = "main") -> str:
        """Get content of a specific file"""
        url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}?ref={branch}"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            # Try master branch
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{file_path}?ref=master"
            response = requests.get(url, headers=self.headers)
            
            if response.status_code != 200:
                raise Exception(f"Error al obtener archivo {file_path}: {response.status_code}")
        
        content_data = response.json()
        
        if content_data.get("encoding") == "base64":
            return base64.b64decode(content_data["content"]).decode('utf-8', errors='ignore')
        
        return content_data.get("content", "")
    
    def get_code_files(self, owner: str, repo: str, file_extensions: List[str] = None) -> Dict[str, str]:
        """Get all code files from the repository"""
        if file_extensions is None:
            file_extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go', '.rs', '.jsx', '.tsx']
        
        tree = self.get_repository_tree(owner, repo)
        code_files = {}
        
        for item in tree:
            if item["type"] == "blob":  # It's a file
                file_path = item["path"]
                
                # Check if it's a code file
                if any(file_path.endswith(ext) for ext in file_extensions):
                    try:
                        content = self.get_file_content(owner, repo, file_path)
                        code_files[file_path] = content
                        print(f"Obtenido: {file_path}")
                    except Exception as e:
                        print(f"Error al obtener {file_path}: {str(e)}")
                        continue
        
        return code_files
    
    def fetch_repository(self, github_url: str) -> Dict:
        """Main method to fetch a complete repository"""
        repo_info = self.parse_github_url(github_url)
        owner = repo_info["owner"]
        repo = repo_info["repo"]
        
        print(f"Obteniendo repositorio: {owner}/{repo}")
        
        # Get repository info
        info = self.get_repository_info(owner, repo)
        
        # Get all code files
        code_files = self.get_code_files(owner, repo)
        
        return {
            "info": info,
            "files": code_files,
            "owner": owner,
            "repo": repo
        }