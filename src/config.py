from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str 
    JWT_SECRET: str
    JWT_ALGORITHM: str
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str
    REDIS_PORT: int
    RESEND_API_KEY: str
    DOMAIN: str

    model_config = SettingsConfigDict(
        env_file=".env", 
        extra="ignore" # ignore unknown env variables, only load the ones defined here
    )
    
Config = Settings()
broker_url = Config.REDIS_URL
result_backend = Config.REDIS_URL
broker_connection_retry_on_startup = True