from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    nvidia_nim_api_key: str = ""
    nvidia_nim_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_nim_model: str = "meta/llama-3.1-70b-instruct"
    groq_api_key: str = ""
    groq_base_url: str = "https://api.groq.com/openai/v1"
    groq_model: str = "llama-3.3-70b-versatile"
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_model: str = "meta-llama/llama-3.3-70b-instruct:free"
    openrouter_app_url: str = "http://localhost:8000"
    gemini_api_key: str = ""
    gemini_base_url: str = "https://generativelanguage.googleapis.com/v1beta/openai"
    gemini_model: str = "gemini-2.0-flash"
    nova_api_key: str = ""
    nova_db_path: str = "data/nova.sqlite3"
    ai_max_tokens: int = 1600
    browser_allowed_hosts: str = "example.com"
    browser_headless: bool = True

    @property
    def allowed_hosts(self) -> set[str]:
        return {host.strip().lower() for host in self.browser_allowed_hosts.split(",") if host.strip()}

settings = Settings()
