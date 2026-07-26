"""FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database.base import Base
from app.database.session import engine
from app.models import document  # noqa: F401 - registers model with Base
from app.api import (
    upload,
    process,
    documents,
    search,
    dashboard,
    export,
    documents_extra,
    rescan,
    image_processing,
    pdf_processing,
    ocr_processing,
)
# Create tables on startup if they don't exist yet (use Alembic migrations for Postgres in Phase 2)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    description="Automatically classify, rename, organize, and search bulk personal documents.",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(upload.router, prefix="/api", tags=["Upload"])
app.include_router(process.router,prefix="/api",tags=["Processing"],)
app.include_router(documents.router, prefix="/api", tags=["Documents"])
app.include_router(documents_extra.router, prefix="/api", tags=["Documents"])
app.include_router(rescan.router, prefix="/api", tags=["Rescan"])
app.include_router(search.router, prefix="/api", tags=["Search"])
app.include_router(dashboard.router, prefix="/api", tags=["Dashboard"])
app.include_router(export.router, prefix="/api", tags=["Export"])
app.include_router(image_processing.router,prefix="/api",tags=["Image Processing"],)
app.include_router(pdf_processing.router,prefix="/api",tags=["PDF Processing"],)
app.include_router(ocr_processing.router,prefix="/api",tags=["OCR Processing"],)


@app.get("/")
def root():
    return {"app": settings.APP_NAME, "status": "running", "docs": "/docs"}


@app.get("/api/health")
def health():
    return {"status": "ok"}

