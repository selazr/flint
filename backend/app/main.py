from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import settings
from .core.db import Base, engine
from .api.v1.routes_search import router as search_router

# Crear tablas en la BD al arrancar (en desarrollo)
Base.metadata.create_all(bind=engine)

app = FastAPI(title=settings.PROJECT_NAME)

#  CORS: permitir llamadas desde el frontend en localhost:3000
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    search_router,
    prefix=settings.API_V1_PREFIX,
    tags=["search"],
)

@app.get("/health")
def health_check():
    return {"status": "ok"}
