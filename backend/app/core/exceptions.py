from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)

def setup_exception_handlers(app: FastAPI) -> None:
    """Setup exception handlers for the FastAPI app"""
    
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        headers = {}
        if settings.ENVIRONMENT.lower() == "development":
            origin = request.headers.get("origin")
            headers = {
                "Access-Control-Allow-Origin": origin or "*",
                "Vary": "Origin",
                "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": request.headers.get("access-control-request-headers", "*"),
            }
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "message": exc.detail,
                "status_code": exc.status_code,
                "type": "http_exception"
            },
            headers=headers,
        )
    
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        headers = {}
        if settings.ENVIRONMENT.lower() == "development":
            origin = request.headers.get("origin")
            headers = {
                "Access-Control-Allow-Origin": origin or "*",
                "Vary": "Origin",
                "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": request.headers.get("access-control-request-headers", "*"),
            }
        return JSONResponse(
            status_code=422,
            content={
                "message": "Validation error",
                "details": exc.errors(),
                "status_code": 422,
                "type": "validation_error"
            },
            headers=headers,
        )
    
    @app.exception_handler(StarletteHTTPException)
    async def starlette_exception_handler(request: Request, exc: StarletteHTTPException):
        headers = {}
        if settings.ENVIRONMENT.lower() == "development":
            origin = request.headers.get("origin")
            headers = {
                "Access-Control-Allow-Origin": origin or "*",
                "Vary": "Origin",
                "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": request.headers.get("access-control-request-headers", "*"),
            }
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "message": exc.detail,
                "status_code": exc.status_code,
                "type": "starlette_exception"
            },
            headers=headers,
        )
    
    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        logger.error(f"Unhandled exception: {exc}", exc_info=True)
        headers = {}
        content = {"message": "Internal server error", "status_code": 500, "type": "internal_error"}
        if settings.ENVIRONMENT.lower() == "development":
            origin = request.headers.get("origin")
            headers = {
                "Access-Control-Allow-Origin": origin or "*",
                "Vary": "Origin",
                "Access-Control-Allow-Methods": "GET, POST, PUT, PATCH, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": request.headers.get("access-control-request-headers", "*"),
            }
            # Include exception detail in dev to aid debugging
            content["detail"] = str(exc)
        return JSONResponse(
            status_code=500,
            content=content,
            headers=headers,
        )