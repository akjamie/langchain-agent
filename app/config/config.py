from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


def find_dotenv(start: Path, max_levels: int = 5) -> Path:
    """
    Find .env file in current directory or parent directories.
    Returns the path to the .env file if found, otherwise returns a
    fallback path.
    """
    # Start from the directory containing this config file
    current_dir = start if start.is_dir() else start.parent

    for level, parent in enumerate([current_dir] + list(current_dir.parents)):
        candidate = parent / ".env"
        if candidate.exists():
            return candidate
        if level >= max_levels:
            break
    # Fallback: return .env in project root
    # config.py is in app/config/, so two levels up is project root
    return current_dir.parent.parent / ".env"


class Settings(BaseSettings):
    DASHSCOPE_API_KEY: str = ""
    HUGGINGFACEHUB_API_TOKEN: str = ""
    TAVILY_API_KEY: str = ""
    QDRANT_URL: str = "http://localhost:6333"
    QDRANT_API_KEY: str = ""
    DEEPSEEK_API_KEY: str = ""
    LANGCHAIN_API_KEY: str = ""
    LANGCHAIN_ENDPOINT: str = ""

    LANGSMITH_API_KEY: str = ""
    LANGSMITH_TRACING: str = ""
    LANGSMITH_ENDPOINT: str = ""
    LANGSMITH_PROJECT: str = ""
    
    # Neo4j Configuration
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USERNAME: str = "neo4j"
    NEO4J_PASSWORD: str = ""

    # Code Embedding Configuration
    EMBEDDING_MODEL: str = "jina-code-embeddings-05b"
    COLLECTION_NAME: str = "code_embeddings"

    PG_DB_URI: str = ""
    MONGODB_URI: str = "mongodb://localhost:27017"

    model_config = SettingsConfigDict(
        env_file=str(find_dotenv(Path(__file__).resolve())),
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra='ignore'
    )


def get_settings() -> Settings:
    return Settings()


if __name__ == "__main__":
    settings = get_settings()
    print(settings.model_dump())
