# Agente Analizador de Repositorios GitHub

Un agente inteligente construido con LangGraph y ChatGPT que puede analizar repositorios de GitHub y responder preguntas sobre el código.

## 🚀 Características

- **Descarga automática de repositorios**: Obtiene todo el código de cualquier repositorio público de GitHub
- **Análisis inteligente**: Utiliza ChatGPT para entender y explicar el código
- **Búsqueda avanzada**: Encuentra funciones, clases y patrones específicos
- **Interfaz conversacional**: Haz preguntas en lenguaje natural sobre el código
- **Soporte multi-lenguaje**: Analiza código en Python, JavaScript, Java, C++, y más

## 📋 Requisitos

- Python 3.8+
- API Key de OpenAI
- Token de GitHub (opcional, para repositorios privados)

## 🛠️ Instalación

1. **Clona o descarga el proyecto**:
   ```bash
   git clone <este-repositorio>
   cd agente-github
   ```

2. **Instala las dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configura las variables de entorno**:
   ```bash
   cp .env.example .env
   ```
   
   Edita el archivo `.env` y añade tu API key:
   ```
   OPENAI_API_KEY=tu_api_key_aqui
   GITHUB_TOKEN=tu_token_opcional
   ```

4. **Ejecuta la aplicación**:
   ```bash
   python main.py
   ```

## 🎮 Uso

### Comandos Disponibles

- `load <url>` - Cargar un repositorio de GitHub
- `ask <pregunta>` - Hacer pregunta sobre el código
- `search <término>` - Buscar término en el código
- `file <ruta>` - Analizar archivo específico
- `files` - Listar todos los archivos
- `info` - Información del repositorio
- `help` - Mostrar ayuda
- `exit` - Salir

### Ejemplos de Uso

```bash
# Cargar un repositorio
> load https://github.com/python/cpython

# Hacer preguntas sobre el código
> ask ¿Cuál es el propósito principal de este proyecto?
> ask ¿Cómo funciona la función main?
> ask ¿Qué patrones de diseño se utilizan?

# Buscar en el código
> search import requests
> search class Database
> search def authenticate

# Analizar archivos específicos
> file src/main.py
> file config/settings.json

# Ver información del repositorio
> info
> files
```

## 🏗️ Arquitectura

El proyecto está estructurado en varios módulos:

- **`github_fetcher.py`**: Maneja la descarga y obtención de repositorios desde GitHub API
- **`code_analyzer.py`**: Integra con ChatGPT para analizar código y responder preguntas
- **`github_agent.py`**: Implementa el workflow de LangGraph para orquestar las operaciones
- **`main.py`**: Interfaz de línea de comandos para interactuar con el agente

## 🔧 Configuración Avanzada

### Modelos de ChatGPT
Puedes cambiar el modelo utilizado editando `code_analyzer.py`:
```python
self.llm = ChatOpenAI(
    api_key=openai_api_key,
    model="gpt-4",  # Cambia a "gpt-3.5-turbo" para un modelo más rápido
    temperature=0.1
)
```

### Tipos de Archivo
Puedes modificar qué tipos de archivo se analizan editando `github_fetcher.py`:
```python
file_extensions = ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.cs', '.php', '.rb', '.go', '.rs']
```

## 🤝 Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto está bajo la Licencia MIT. Ver `LICENSE` para más detalles.

## ⚠️ Limitaciones

- Solo funciona con repositorios públicos (a menos que proporciones un token de GitHub)
- Limitado por los tokens del modelo de ChatGPT
- Los repositorios muy grandes pueden tardar tiempo en procesarse
- Requiere conexión a Internet para funcionar

## 🆘 Solución de Problemas

### Error: "OPENAI_API_KEY no encontrada"
Asegúrate de que el archivo `.env` existe y contiene tu API key válida.

### Error: "Error al obtener repositorio"
Verifica que la URL del repositorio sea correcta y que el repositorio sea público.

### Respuestas incompletas
Los repositorios muy grandes pueden requerir múltiples consultas. Intenta hacer preguntas más específicas sobre archivos particulares.