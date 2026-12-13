from pymongo import MongoClient
from pymongo.server_api import ServerApi
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGODB_URI: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()

client = MongoClient(
    settings.MONGODB_URI,
    server_api=ServerApi("1")
)

db = client["event_ticket_booking"]


def get_database():
    return db