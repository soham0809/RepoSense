from fastapi import FastAPI
from .router import router as ingest_router

app = FastAPI(title="InsightSphere Ingestion Service")
app.include_router(ingest_router)
