from pydantic import BaseModel
from datetime import date

class JuegoBase(BaseModel):
    nombre: str
    genero: str
    plataforma: str
    fecha_lanzamiento: date
    precio: float

class JuegoCreate(JuegoBase):
    pass

class JuegoUpdate(JuegoBase):
    pass

class JuegoResponse(JuegoBase):
    id: int

    class Config:
        orm_mode = True
