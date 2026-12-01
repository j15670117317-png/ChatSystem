import os
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_DIR = Path(__file__).parents[2]
ENV_FILE = ENV_DIR / '.env'

class Setting(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding='utf-8',
        extra='ignore'
    )
    api_key:str = os.getenv('API_KEY')
    base_url :str = os.getenv('BASE_URL')

    chat_model:str = os.getenv('CHAT_MODEL')
    embedding_model:str = os.getenv('EMBEDDING_MODEL')

    database_url:str
    commerce_api_base_url:str
settings = Setting()
if __name__ == '__main__':
    print(ENV_DIR)