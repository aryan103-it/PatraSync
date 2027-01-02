from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env")

    database_hostname: str
    database_port: str
    database_username: str
    database_password: str
    database_name: str
    database_ssl_mode: str

    secret_key: str
    algorithm: str
    access_token_expire_minutes: int

    email: str
    email_password: str


settings = Settings()
