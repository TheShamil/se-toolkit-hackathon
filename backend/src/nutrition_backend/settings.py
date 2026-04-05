"""Configuration for the nutrition backend."""

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = Field(default="nutrition-backend", alias="NAME")
    debug: bool = Field(default=False, alias="DEBUG")
    address: str = Field(default="0.0.0.0", alias="ADDRESS")
    port: int = Field(default=8000, alias="PORT")
    reload: bool = Field(default=False, alias="RELOAD")

    api_key: str = Field(default="change-me", alias="NUTRITION_API_KEY")

    db_host: str = Field(default="postgres", alias="DB_HOST")
    db_port: int = Field(default=5432, alias="DB_PORT")
    db_name: str = Field(default="nutrition", alias="DB_NAME")
    db_user: str = Field(default="nutrition_user", alias="DB_USER")
    db_password: str = Field(default="change-me", alias="DB_PASSWORD")


settings = Settings.model_validate({})
