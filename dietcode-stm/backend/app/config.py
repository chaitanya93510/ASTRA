from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: str = "development"
    orbital_data_mode: str = "demo"
    database_url: str = ""
    gemini_api_key: str = ""
    openai_api_key: str = ""
    space_track_username: str = ""
    space_track_password: str = ""
    aws_region: str = ""
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
