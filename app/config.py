from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    llm_provider: str = "openai"
    openai_api_key: str = ""
    openai_model: str = "gpt-6.3-astra"
    ollama_base_url: str = "http://localhost:11434/v1"
    ollama_model: str = "qwen3:4b"
    tia_mcp_project: str = ""
    tia_mcp_dotnet: str = "dotnet"
    tia_mcp_args: str = "--access-mode read-write"
    host: str = "127.0.0.1"
    port: int = 8765

settings = Settings()
