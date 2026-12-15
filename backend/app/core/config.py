from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "ShopFlow"
    APP_ENV: str = "development"
    LLM_PROVIDER: str = "mock"

    DATABASE_URL: str

    ANTHROPIC_API_KEY: str = ""
    CLAUDE_MODEL: str = ""

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


settings = Settings()
