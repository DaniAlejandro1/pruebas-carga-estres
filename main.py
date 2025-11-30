from fastapi import FastAPI, Request
from prometheus_fastapi_instrumentator import Instrumentator
from prometheus_client import Counter, Histogram, Gauge
from database import Base, engine, SessionLocal
from routers.games import router as games_router
from models import Juego
import time
import logging
from datetime import datetime

# Configuración de logging para análisis detallado
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('api_performance.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Crea las tablas en la BD si no existen
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="API de Gestión de Juegos",
    description="Sistema para gestión de repositorio de juegos con pruebas de carga y estrés",
    version="1.0.0"
)

# Métricas personalizadas de Prometheus para análisis detallado
request_count = Counter(
    'api_requests_total',
    'Total de solicitudes HTTP',
    ['method', 'endpoint', 'status']
)

request_duration = Histogram(
    'api_request_duration_seconds',
    'Duración de las solicitudes HTTP en segundos',
    ['method', 'endpoint']
)

active_requests = Gauge(
    'api_active_requests',
    'Número de solicitudes activas actualmente'
)

database_operations = Counter(
    'database_operations_total',
    'Total de operaciones en la base de datos',
    ['operation', 'table']
)

errors_total = Counter(
    'api_errors_total',
    'Total de errores en la API',
    ['error_type', 'endpoint']
)

# Middleware para logging y métricas detalladas
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    active_requests.inc()
    
    # Log de inicio de request
    logger.info(f"Inicio Request: {request.method} {request.url.path}")
    
    try:
        response = await call_next(request)
        duration = time.time() - start_time
        
        # Registrar métricas
        request_count.labels(
            method=request.method,
            endpoint=request.url.path,
            status=response.status_code
        ).inc()
        
        request_duration.labels(
            method=request.method,
            endpoint=request.url.path
        ).observe(duration)
        
        # Log detallado de respuesta
        logger.info(
            f"Fin Request: {request.method} {request.url.path} | "
            f"Status: {response.status_code} | Duración: {duration:.3f}s"
        )
        
        return response
    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Error Request: {request.method} {request.url.path} | "
            f"Error: {str(e)} | Duración: {duration:.3f}s"
        )
        errors_total.labels(
            error_type=type(e).__name__,
            endpoint=request.url.path
        ).inc()
        raise
    finally:
        active_requests.dec()

# Instrumentación de Prometheus
Instrumentator(
    excluded_handlers=["/metrics", "/health", "/docs", "/openapi.json"] 
).instrument(
    app
).expose(
    app,
    endpoint="/metrics",
)

# Endpoint de health para monitoreo
@app.get("/health", tags=["health"])
def health_check():
    """Endpoint para verificar el estado de la API y la base de datos"""
    try:
        db = SessionLocal()
        # Verificar conexión a la base de datos
        db.execute("SELECT 1")
        games_count = db.query(Juego).count()
        db.close()
        
        return {
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
            "database": "connected",
            "games_count": games_count
        }
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        return {
            "status": "unhealthy",
            "timestamp": datetime.now().isoformat(),
            "database": "disconnected",
            "error": str(e)
        }

# Endpoint raíz con información
@app.get("/", tags=["info"])
def root():
    """Información básica de la API"""
    return {
        "message": "API de Gestión de Juegos",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
        "metrics": "/metrics"
    }

app.include_router(games_router)
