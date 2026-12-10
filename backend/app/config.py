from __future__ import annotations # It kind of delays the evaluation of type annotations at runtime (by converting them into strings at compile time) 
from functools import lru_cache # For saving result of a function, making sure it runs only once
from pathlib import Path # To handle cross-platform paths
from typing import Literal # Restricts a variable to limited set of allowed values

from pydantic import Field, SecretStr, model_validator
# Field: adds constraints and rules to settings fields (used here for min_length, gt, ge, and other checks)
# SecretStr is used for masking the keys here to prevent accidental logging or printing
# model_validator for writing custom validation logic

from pydantic_settings import BaseSettings, SettingsConfigDict # To read values from the env file. also they support type conversions and stuff

REPO_ROOT=Path(__file__).resolve().parents[2]
# __file__ gives the path to this file (config.py)
# .resolve() to convert this path to absolute path
# .parents[2]: this is like ../../ (walk 2 levels out of the file you are in to reach the .env)

class Settings(BaseSettings):
    model_config=SettingsConfigDict(
        env_file=REPO_ROOT/".env",
        env_file_encoding="utf-8",
        extra="ignore", # If there are extra variables present in .env that is not listed in this Settings class, ignore them (or else the system might crash)
        case_sensitive=False
    )
    app_env: Literal["development", "production"]="development" # app_env can have values "development" (default value in case no value present, prevents possible errors) and "production" only, otherwise the system throws a validation error. 
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"]="INFO" # Here, INFO is default
    cors_origins: str="" # Default empty string

    cohere_api_key: SecretStr # No default value so required field
    embedding_model: str=Field(min_length=1) # To prevent ""
    embedding_dim: int=Field(gt=0)
    embed_batch_size: int=Field(default=96, gt=0, le=96) # This is the batch size. 96 here is the Cohere payload limit. le=96 makes sure if someone alters embed batch size in the .env file, it is validated to avoid api crash at runtime

    qdrant_url: str=Field(min_length=1)
    qdrant_api_key: SecretStr
    qdrant_collection: str=Field(default="mini_rag_chunks", min_length=1)
    upsert_batch_size: int=Field(default=64, gt=0)

    chunk_size_chars: int=Field(default=1000, ge=100)
    chunk_overlap_chars: int=Field(default=150, ge=0)
    max_upload_mb: int=Field(default=5, gt=0)
    max_text_chars: int=Field(default=200000, gt=0)

    provider_timeout_seconds: float=Field(default=30, gt=0)
    provider_max_retries: int=Field(default=2, ge=0, le=5)

    @model_validator(mode="after") # Triggers after the values are extracted from .env without any errors
    def _validate_chunking(self)->"Settings":
        if self.chunk_overlap_chars>=self.chunk_size_chars:
            raise ValueError("Chunk overlap chars has to be smaller than Chunk Size Chars or RAG doesn't make sense. Refer backend/config")
        return self # Required with (mode="after") so pydantic gets the validated object back. Just a syntax, nothing else

    @property # Necessary here as it lets you access settings.cors_origin_list without the parentheses (like a regular attribute) while not triggering the function itself
    def cors_origin_list(self)->list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()] # [""] returned as [] for empty strings

@lru_cache(maxsize=1) # Why read or validate .env files on every HTTPS request when you can just cache it and improve time
def get_settings()->Settings:
    return Settings() # This is the instance creation step where pydantic automatically loads settings once per process and raises a clear validation error if something's not right



# Notes:
# We could have used raw os.getenv or python-decouple or dynaconf instead of this Settings class + pydantic code, but since pydantic comes with FastAPI, we'd use that only
# embedding model and embedding dim have no defaults here and are required fields. Why? Because Vector DB needs exact dimensions of the vectors it stores, so different embedding models have different vector size.