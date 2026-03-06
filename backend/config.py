from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    openai_api_key: str
    cors_origin: str = "http://localhost:3000"
    max_image_bytes: int = 10 * 1024 * 1024  # 10 MB upload limit
    max_image_px: int = 1024                  # longest edge after resize

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()
