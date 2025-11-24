from fastapi import FastAPI
from database import Base, engine
from routers.games import router as games_router

# Crea las tablas en la BD si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(games_router)
