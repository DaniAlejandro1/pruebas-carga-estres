from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from prometheus_client import Counter
import logging
import time

from database import SessionLocal
from models import Juego
from schemas import JuegoCreate, JuegoUpdate, JuegoResponse

router = APIRouter(prefix="/games", tags=["games"])
logger = logging.getLogger(__name__)

# Métricas específicas para operaciones de juegos
games_operations = Counter(
    'games_operations_total',
    'Total de operaciones CRUD en juegos',
    ['operation', 'status']
)

# Dependencia para obtener la DB
def get_db():
    """Generador de sesión de base de datos con logging"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# /games [GET]: Obtener todos los juegos
@router.get("/", response_model=list[JuegoResponse])
def get_all_games(db: Session = Depends(get_db)):
    """
    Obtiene la lista completa de todos los juegos almacenados.
    
    - **Retorna**: Lista de juegos con todos sus atributos
    """
    try:
        start_time = time.time()
        games = db.query(Juego).all()
        duration = time.time() - start_time
        
        logger.info(f"GET /games - Retornados {len(games)} juegos en {duration:.3f}s")
        games_operations.labels(operation='read_all', status='success').inc()
        
        return games
    except Exception as e:
        logger.error(f"Error en GET /games: {str(e)}")
        games_operations.labels(operation='read_all', status='error').inc()
        raise HTTPException(status_code=500, detail=f"Error al obtener juegos: {str(e)}")


# /games/<id> [GET]: Obtener un juego por ID
@router.get("/{id}", response_model=JuegoResponse)
def get_game_by_id(id: int, db: Session = Depends(get_db)):
    """
    Obtiene un juego específico por su ID.
    
    - **id**: ID único del juego
    - **Retorna**: Datos completos del juego solicitado
    """
    try:
        start_time = time.time()
        game = db.query(Juego).filter(Juego.id == id).first()
        duration = time.time() - start_time
        
        if not game:
            logger.warning(f"GET /games/{id} - Juego no encontrado")
            games_operations.labels(operation='read_one', status='not_found').inc()
            raise HTTPException(status_code=404, detail="Juego no encontrado")
        
        logger.info(f"GET /games/{id} - Juego encontrado: {game.nombre} en {duration:.3f}s")
        games_operations.labels(operation='read_one', status='success').inc()
        return game
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error en GET /games/{id}: {str(e)}")
        games_operations.labels(operation='read_one', status='error').inc()
        raise HTTPException(status_code=500, detail=f"Error al obtener juego: {str(e)}")


# /games [POST]: Crear un nuevo juego
@router.post("/", response_model=JuegoResponse, status_code=201)
def create_game(game: JuegoCreate, db: Session = Depends(get_db)):
    """
    Crea un nuevo juego en el repositorio.
    
    - **nombre**: Nombre del juego
    - **genero**: Género del juego (ej: Aventura, Acción, RPG)
    - **plataforma**: Plataforma (ej: PC, PlayStation, Xbox)
    - **fecha_lanzamiento**: Fecha de lanzamiento (formato: YYYY-MM-DD)
    - **precio**: Precio del juego
    - **Retorna**: Juego creado con su ID asignado
    """
    try:
        start_time = time.time()
        new_game = Juego(**game.dict())
        db.add(new_game)
        db.commit()
        db.refresh(new_game)
        duration = time.time() - start_time
        
        logger.info(f"POST /games - Juego creado: {new_game.nombre} (ID: {new_game.id}) en {duration:.3f}s")
        games_operations.labels(operation='create', status='success').inc()
        
        return new_game
    except Exception as e:
        db.rollback()
        logger.error(f"Error en POST /games: {str(e)}")
        games_operations.labels(operation='create', status='error').inc()
        raise HTTPException(status_code=500, detail=f"Error al crear juego: {str(e)}")


# /games/<id> [PUT]: Actualizar un juego existente
@router.put("/{id}", response_model=JuegoResponse)
def update_game(id: int, game: JuegoUpdate, db: Session = Depends(get_db)):
    """
    Actualiza los datos de un juego existente.
    
    - **id**: ID del juego a actualizar
    - **Requiere**: Todos los campos del juego (nombre, genero, plataforma, fecha_lanzamiento, precio)
    - **Retorna**: Juego actualizado con los nuevos datos
    """
    try:
        start_time = time.time()
        db_game = db.query(Juego).filter(Juego.id == id).first()

        if not db_game:
            logger.warning(f"PUT /games/{id} - Juego no encontrado")
            games_operations.labels(operation='update', status='not_found').inc()
            raise HTTPException(status_code=404, detail="Juego no encontrado")

        for key, value in game.dict().items():
            setattr(db_game, key, value)

        db.commit()
        db.refresh(db_game)
        duration = time.time() - start_time
        
        logger.info(f"PUT /games/{id} - Juego actualizado: {db_game.nombre} en {duration:.3f}s")
        games_operations.labels(operation='update', status='success').inc()
        
        return db_game
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error en PUT /games/{id}: {str(e)}")
        games_operations.labels(operation='update', status='error').inc()
        raise HTTPException(status_code=500, detail=f"Error al actualizar juego: {str(e)}")


# /games/<id> [DELETE]: Eliminar un juego
@router.delete("/{id}")
def delete_game(id: int, db: Session = Depends(get_db)):
    """
    Elimina un juego del repositorio.
    
    - **id**: ID del juego a eliminar
    - **Retorna**: Mensaje de confirmación
    """
    try:
        start_time = time.time()
        db_game = db.query(Juego).filter(Juego.id == id).first()

        if not db_game:
            logger.warning(f"DELETE /games/{id} - Juego no encontrado")
            games_operations.labels(operation='delete', status='not_found').inc()
            raise HTTPException(status_code=404, detail="Juego no encontrado")

        game_name = db_game.nombre
        db.delete(db_game)
        db.commit()
        duration = time.time() - start_time
        
        logger.info(f"DELETE /games/{id} - Juego eliminado: {game_name} en {duration:.3f}s")
        games_operations.labels(operation='delete', status='success').inc()
        
        return {
            "message": "Juego eliminado correctamente",
            "id": id,
            "nombre": game_name
        }
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        logger.error(f"Error en DELETE /games/{id}: {str(e)}")
        games_operations.labels(operation='delete', status='error').inc()
        raise HTTPException(status_code=500, detail=f"Error al eliminar juego: {str(e)}")
