

from typing import List, Literal, Optional
from pydantic import BaseModel, Field, validator


class PredictionRequest(BaseModel):

    name: str = Field(..., min_length=1, max_length=100, description='Name to predict')
    threshold: Optional[float] = Field(
        None,
        ge=0.0,
        le=100.0,
        description='Confidence threshold (0-100)'
    )
    language_hint: Optional[Literal['ar', 'en']] = Field(
        None,
        description='Optional language hint'
    )
    
    @validator('name')
    def name_must_not_be_empty(cls, v):
        if not v.strip():
            raise ValueError('Name cannot be empty')
        return v.strip()


class BatchPredictionRequest(BaseModel):

    names: List[str] = Field(
        ...,
        min_items=1,
        max_items=100,
        description='List of names to predict'
    )
    threshold: Optional[float] = Field(
        None,
        ge=0.0,
        le=100.0,
        description='Confidence threshold (0-100)'
    )
    
    @validator('names')
    def validate_names(cls, v):
        cleaned_names = [name.strip() for name in v if name.strip()]
        if not cleaned_names:
            raise ValueError('At least one valid name is required')
        return cleaned_names


class PredictionResponse(BaseModel):

    input: str = Field(..., description='Original input name')
    gender: Literal['male', 'female', 'unknown'] = Field(
        ...,
        description='Predicted gender'
    )
    confidence: float = Field(
        ...,
        ge=0.0,
        le=100.0,
        description='Confidence score (0-100)'
    )
    language: Literal['ar', 'en', 'unknown'] = Field(
        ...,
        description='Detected language'
    )
    matched_name: Optional[str] = Field(
        None,
        description='Matched name from dataset'
    )
    frequency: Optional[int] = Field(
        None,
        description='Frequency of matched name in dataset'
    )


class BatchPredictionResponse(BaseModel):
    results: List[PredictionResponse] = Field(
        ...,
        description='List of prediction results'
    )
    total: int = Field(..., description='Total number of predictions')


class HealthResponse(BaseModel):
    status: str = Field(..., description='Service status')
    version: str = Field(..., description='API version')
    datasets_loaded: bool = Field(..., description='Whether datasets are loaded')


class StatisticsResponse(BaseModel):
    arabic_dataset: dict = Field(..., description='Arabic dataset statistics')
    english_dataset: dict = Field(..., description='English dataset statistics')
    cache_size: int = Field(..., description='Number of cached predictions')
    default_threshold: float = Field(..., description='Default confidence threshold')


class ErrorResponse(BaseModel):
    error: str = Field(..., description='Error type')
    message: str = Field(..., description='Error message')
    detail: Optional[str] = Field(None, description='Additional error details')

