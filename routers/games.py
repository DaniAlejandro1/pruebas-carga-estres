from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session


from database import SessionLocal
from models import Juego
from schemas import JuegoCreate, JuegoUpdate, JuegoResponse

router = APIRouter(prefix="/games", tags=["games"])


# Dependencia para obtener la DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# /games [GET]
@router.get("/", response_model=list[JuegoResponse])
def get_all_games(db: Session = Depends(get_db)):
    return db.query(Juego).all()


# /games/<id> [GET]
@router.get("/{id}", response_model=JuegoResponse)
def get_game_by_id(id: int, db: Session = Depends(get_db)):
    game = db.query(Juego).filter(Juego.id == id).first()
    if not game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")
    return game


# /games [POST]
@router.post("/", response_model=JuegoResponse, status_code=201)
def create_game(game: JuegoCreate, db: Session = Depends(get_db)):
    new_game = Juego(**game.dict())
    db.add(new_game)
    db.commit()
    db.refresh(new_game)
    return new_game


# /games/<id> [PUT]
@router.put("/{id}", response_model=JuegoResponse)
def update_game(id: int, game: JuegoUpdate, db: Session = Depends(get_db)):
    db_game = db.query(Juego).filter(Juego.id == id).first()

    if not db_game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")

    for key, value in game.dict().items():
        setattr(db_game, key, value)

    db.commit()
    db.refresh(db_game)
    return db_game


# /games/<id> [DELETE]
@router.delete("/{id}")
def delete_game(id: int, db: Session = Depends(get_db)):
    db_game = db.query(Juego).filter(Juego.id == id).first()

    if not db_game:
        raise HTTPException(status_code=404, detail="Juego no encontrado")

    db.delete(db_game)
    db.commit()
    return {"message": "Juego eliminado correctamente"}
