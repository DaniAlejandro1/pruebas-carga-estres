from sqlalchemy import Column, Integer, String, Float, Date
from database import Base

class Juego(Base):
    __tablename__ = "juegos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String)
    genero = Column(String)
    plataforma = Column(String)
    fecha_lanzamiento = Column(Date)
    precio = Column(Float)
