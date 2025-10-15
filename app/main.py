

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from app.config import settings
from app.core.predictor import GenderPredictor
from app.utils.preprocessing import load_dataset
from app.models.schemas import HealthResponse, ErrorResponse
from app.api.routes import router



logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)



predictor: GenderPredictor = None


@asynccontextmanager
async def lifespan(app: FastAPI):

    global predictor
    
    logger.info('Starting Gender Predictor API...')
    
    try:

        logger.info(f'Loading Arabic dataset from: {settings.arabic_dataset_path}')
        arabic_df = load_dataset(settings.arabic_dataset_path)
        logger.info(f'Loaded {len(arabic_df)} Arabic names')
        
        logger.info(f'Loading English dataset from: {settings.english_dataset_path}')
        english_df = load_dataset(settings.english_dataset_path)
        logger.info(f'Loaded {len(english_df)} English names')
        

        predictor = GenderPredictor(
            arabic_dataset=arabic_df,
            english_dataset=english_df,
            default_threshold=settings.default_confidence_threshold
        )
        
        logger.info('Predictor initialized successfully')
        logger.info(f'Default confidence threshold: {settings.default_confidence_threshold}')
        
    except FileNotFoundError as e:
        logger.error(f'Dataset file not found: {e}')
        logger.error('Please ensure datasets are placed in the correct location')
        raise
    except Exception as e:
        logger.error(f'Failed to initialize predictor: {e}')
        raise
    
    yield
    

    logger.info('Shutting down Gender Predictor API...')
    if predictor:
        predictor.clear_cache()
    logger.info('Shutdown complete')



app = FastAPI(
    title=settings.api_title,
    version=settings.api_version,
    description=settings.api_description,
    lifespan=lifespan,
    docs_url='/docs',
    redoc_url='/redoc',
    openapi_url='/openapi.json'
)



app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)



@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):

    return JSONResponse(
        status_code=400,
        content=ErrorResponse(
            error='validation_error',
            message='Invalid request data',
            detail=str(exc)
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):

    logger.error(f'Unhandled exception: {exc}', exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error='internal_server_error',
            message='An unexpected error occurred',
            detail=str(exc) if settings.environment == 'development' else None
        ).dict()
    )



@app.get(
    '/health',
    response_model=HealthResponse,
    tags=['health'],
    summary='Health check',
    description='Check if the service is healthy and datasets are loaded'
)
async def health_check() -> HealthResponse:

    return HealthResponse(
        status='healthy',
        version=settings.api_version,
        datasets_loaded=predictor is not None
    )


@app.get(
    '/',
    tags=['root'],
    summary='Root endpoint',
    description='API information and links'
)
async def root() -> dict:

    return {
        'name': settings.api_title,
        'version': settings.api_version,
        'description': settings.api_description,
        'docs': '/docs',
        'health': '/health',
        'endpoints': {
            'predict_single': 'GET /api/v1/predict-gender?name=<name>',
            'predict_batch': 'POST /api/v1/predict-gender/batch',
            'statistics': 'GET /api/v1/statistics',
            'clear_cache': 'POST /api/v1/cache/clear'
        }
    }



app.include_router(router)



if __name__ == '__main__':
    import uvicorn
    uvicorn.run(
        'app.main:app',
        host=settings.host,
        port=settings.port,
        reload=settings.environment == 'development'
    )

