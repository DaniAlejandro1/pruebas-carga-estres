from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator
from database import Base, engine
from routers.games import router as games_router

# Crea las tablas en la BD si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI()


Instrumentator(
    excluded_handlers=["/metrics"] 
).instrument(
    app
).expose(
    app,
    endpoint="/metrics",
)

app.include_router(games_router)
