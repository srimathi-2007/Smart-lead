"""Global exception handling middleware for safe API error responses."""

from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend.app.core.logging import logger
from ml_engine.src.data.load_data import DatasetNotFoundError
from ml_engine.src.pipelines.prediction_pipeline import ModelArtifactsNotFoundError


def register_exception_handlers(app: FastAPI) -> None:
    """Attach safe, structured exception handlers to the FastAPI app."""

    @app.exception_handler(DatasetNotFoundError)
    async def dataset_missing_handler(_request: Request, exc: DatasetNotFoundError):
        return JSONResponse(
            status_code=404,
            content={"detail": str(exc), "error_code": "DATASET_NOT_FOUND"},
        )

    @app.exception_handler(ModelArtifactsNotFoundError)
    async def model_missing_handler(_request: Request, exc: ModelArtifactsNotFoundError):
        return JSONResponse(
            status_code=503,
            content={"detail": str(exc), "error_code": "MODEL_NOT_TRAINED"},
        )

    @app.exception_handler(ValueError)
    async def value_error_handler(_request: Request, exc: ValueError):
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc), "error_code": "VALIDATION_ERROR"},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(_request: Request, exc: Exception):
        logger.exception("Unhandled API error: %s", exc)
        return JSONResponse(
            status_code=500,
            content={
                "detail": "An internal server error occurred. Please try again or check logs.",
                "error_code": "INTERNAL_SERVER_ERROR",
            },
        )
