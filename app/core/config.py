#loaging enviornment variables 

from functools import lru_cache #to store the result of any function inside a memomry
from pathlib import Path 
from pydantic_settings import BaseSettings, SettingsConfigDict #(loads env variables, settings kaha se load hongi)

BASE_DIR = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    app_name: str= "AGENT-AI"
    app_env: str = 'development'
    groq_api_key: str = "GROQ_API_KEY"
    openai_api_key: str = "OPENAI_API_KEY"
    groq_model: str = "openai/gpt-oss-20b"
    tavily_api_key: str = "TAVILY_API_KEY"
    pinecone_api_key: str = "PINECONE_API_KEY"
    pinecone_index_name: str = "fde-it-support-rag"
    pinecone_namespace: str = "company-it-kb"
    embedding_model: str = "BAAI/bge-small-en-v1.5"
    top_k: int = 4
    max_retries: int = 1
    admin_api_key: str = "change-me"
    audit_db_path: str = str(BASE_DIR / "data" / "audit.db") #all the conversation get saved
    upload_dir: str = str(BASE_DIR / "uploads")
    sample_kb_dir: str = str(BASE_DIR / "data" / "sample_kb")

    model_config = SettingsConfigDict(env_file=str(BASE_DIR / ".env"), extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

