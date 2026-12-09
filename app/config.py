from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    nvidia_nim_api_key: str = ""
    nvidia_nim_base_url: str = "https://integrate.api.nvidia.com/v1"
    nvidia_nim_model: str = "meta/llama-3.1-70b-instruct"
    nova_api_key: str = ""
    browser_allowed_hosts: str = "example.com"
    browser_headless: bool = True

    @property
    def allowed_hosts(self) -> set[str]:
        return {host.strip().lower() for host in self.browser_allowed_hosts.split(",") if host.strip()}

settings = Settings()
