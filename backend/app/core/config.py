from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "RBAC Admin"

    MYSQL_HOST: str = "127.0.0.1"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = "1234"
    MYSQL_DB: str = "rbac_admin"

    SQLALCHEMY_ECHO: bool = False

    JWT_SECRET_KEY: str = "change-me-to-a-very-secret-string"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    RBAC_LEVEL_ROLE_CODES: str = '{"super":["super_admin","super"],"admin":["admin","manager"],"user":["user","member","staff"]}'

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()


def get_mysql_url() -> str:
    return (
        f"mysql+pymysql://{settings.MYSQL_USER}:"
        f"{settings.MYSQL_PASSWORD}@{settings.MYSQL_HOST}:"
        f"{settings.MYSQL_PORT}/{settings.MYSQL_DB}?charset=utf8mb4"
    )

