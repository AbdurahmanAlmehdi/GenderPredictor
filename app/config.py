

import os
from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):

    host: str = Field(default='0.0.0.0', alias='HOST')
    port: int = Field(default=8000, alias='PORT')
    environment: str = Field(default='development', alias='ENVIRONMENT')
    

    arabic_dataset_path: str = Field(
        default='datasets/arabic_names.csv',
        alias='ARABIC_DATASET_PATH'
    )
    english_dataset_path: str = Field(
        default='datasets/english_names.csv',
        alias='ENGLISH_DATASET_PATH'
    )
    

    default_confidence_threshold: float = Field(
        default=70.0,
        alias='DEFAULT_CONFIDENCE_THRESHOLD'
    )
    max_batch_size: int = Field(default=100, alias='MAX_BATCH_SIZE')
    

    redis_host: str = Field(default='localhost', alias='REDIS_HOST')
    redis_port: int = Field(default=6379, alias='REDIS_PORT')
    redis_db: int = Field(default=0, alias='REDIS_DB')
    redis_enabled: bool = Field(default=False, alias='REDIS_ENABLED')
    

    database_url: Optional[str] = Field(default=None, alias='DATABASE_URL')
    

    api_title: str = Field(
        default='Gender Predictor API',
        alias='API_TITLE'
    )
    api_version: str = Field(default='1.0.0', alias='API_VERSION')
    api_description: str = Field(
        default='AI-powered gender prediction API supporting Arabic and English names',
        alias='API_DESCRIPTION'
    )
    
    class Config:

        env_file = '.env'
        env_file_encoding = 'utf-8'
        case_sensitive = False



settings = Settings()

