

from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import JSONResponse

from app.models.schemas import (
    PredictionResponse,
    BatchPredictionRequest,
    BatchPredictionResponse,
    HealthResponse,
    StatisticsResponse,
    ErrorResponse
)
from app.core.predictor import GenderPredictor, PredictionResult
from app.config import settings



router = APIRouter(prefix='/api/v1', tags=['prediction'])


def get_predictor() -> GenderPredictor:
    from app.main import predictor
    return predictor


def result_to_response(result: PredictionResult) -> PredictionResponse:
    return PredictionResponse(
        input=result.input_name,
        gender=result.gender,
        confidence=round(result.confidence, 2),
        language=result.language,
        matched_name=result.matched_name,
        frequency=result.frequency
    )


@router.get(
    '/predict-gender',
    response_model=PredictionResponse,
    summary='Predict gender for a single name',
    description='Predict the gender of a given name using AI-powered analysis',
    responses={
        200: {'description': 'Successful prediction'},
        400: {'model': ErrorResponse, 'description': 'Invalid request'},
        500: {'model': ErrorResponse, 'description': 'Internal server error'}
    }
)
async def predict_gender(
    name: str = Query(
        ...,
        min_length=1,
        max_length=100,
        description='Name to predict gender for'
    ),
    threshold: Optional[float] = Query(
        None,
        ge=0.0,
        le=100.0,
        description='Minimum confidence threshold (0-100)'
    ),
    language_hint: Optional[str] = Query(
        None,
        regex='^(ar|en)$',
        description='Optional language hint (ar or en)'
    ),
    predictor: GenderPredictor = Depends(get_predictor)
) -> PredictionResponse:
    try:

        result = predictor.predict(
            name=name,
            threshold=threshold,
            language_hint=language_hint
        )
        
        return result_to_response(result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f'Prediction failed: {str(e)}'
        )


@router.post(
    '/predict-gender/batch',
    response_model=BatchPredictionResponse,
    summary='Predict gender for multiple names',
    description='Batch prediction endpoint for multiple names',
    responses={
        200: {'description': 'Successful batch prediction'},
        400: {'model': ErrorResponse, 'description': 'Invalid request'},
        500: {'model': ErrorResponse, 'description': 'Internal server error'}
    }
)
async def predict_gender_batch(
    request: BatchPredictionRequest,
    predictor: GenderPredictor = Depends(get_predictor)
) -> BatchPredictionResponse:

    try:

        if len(request.names) > settings.max_batch_size:
            raise HTTPException(
                status_code=400,
                detail=f'Batch size exceeds maximum of {settings.max_batch_size}'
            )
        
        results = predictor.predict_batch(
            names=request.names,
            threshold=request.threshold
        )
        

        response_results = [result_to_response(r) for r in results]
        
        return BatchPredictionResponse(
            results=response_results,
            total=len(response_results)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f'Batch prediction failed: {str(e)}'
        )


@router.get(
    '/statistics',
    response_model=StatisticsResponse,
    summary='Get dataset statistics',
    description='Get statistics about loaded datasets and cache'
)
async def get_statistics(
    predictor: GenderPredictor = Depends(get_predictor)
) -> StatisticsResponse:

    try:
        stats = predictor.get_statistics()
        return StatisticsResponse(**stats)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f'Failed to retrieve statistics: {str(e)}'
        )


@router.post(
    '/cache/clear',
    summary='Clear prediction cache',
    description='Clear the in-memory prediction cache'
)
async def clear_cache(
    predictor: GenderPredictor = Depends(get_predictor)
) -> dict:

    try:
        predictor.clear_cache()
        return {
            'status': 'success',
            'message': 'Cache cleared successfully'
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f'Failed to clear cache: {str(e)}'
        )

