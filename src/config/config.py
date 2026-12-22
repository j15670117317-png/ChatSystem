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

    database_url:str = os.getenv('DATABASE_URL')
    commerce_api_base_url:str = os.getenv('COMMERCE_API_BASE_URL')

    vision_model:str = os.getenv('VISION_MODEL')

    #minio config
    minio_endpoint:str = os.getenv('MINIO_ENDPOINT')
    minio_access_key:str = os.getenv('MINIO_ACCESS_KEY')
    minio_secret_key:str = os.getenv('MINIO_SECRET_KEY')
    minio_bucket_name:str = os.getenv('MINIO_BUCKET_NAME')
    minio_secure:bool = os.getenv('MINIO_SECURE')


settings = Setting()
if __name__ == '__main__':
    print(ENV_DIR)