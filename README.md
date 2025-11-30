# 🎮 API de Gestión de Juegos - Pruebas de Carga y Estrés

**Curso:** ICC735-1: PRUEBAS DE SOFTWARE  
**Fecha:** Noviembre 2025  
**Sistema:** API REST con pruebas de rendimiento  

## 📋 Descripción del Proyecto

Sistema de gestión de juegos desarrollado con FastAPI y PostgreSQL, incluyendo pruebas de carga y estrés con Grafana K6. El proyecto implementa operaciones CRUD completas con monitoreo mediante Prometheus y Grafana.

### Características Principales

- ✅ API REST con FastAPI (Python 3.12)
- ✅ Base de datos PostgreSQL 17
- ✅ Operaciones CRUD completas sobre juegos
- ✅ Logging detallado de rendimiento
- ✅ Métricas personalizadas con Prometheus
- ✅ Visualización con Grafana
- ✅ Pruebas de carga (100 usuarios concurrentes)
- ✅ Pruebas de estrés (400 usuarios - punto de quiebre)
- ✅ Generación automática de reportes

## 🏗️ Arquitectura del Sistema

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   K6 Test   │────▶│   FastAPI    │────▶│ PostgreSQL  │
│  (Cliente)  │◀────│ Puerto 8000  │◀────│ Puerto 5432 │
└─────────────┘     └──────┬───────┘     └─────────────┘
                           │
                           ▼
                    ┌──────────────┐     ┌─────────────┐
                    │  Prometheus  │────▶│   Grafana   │
                    │ Puerto 9090  │     │ Puerto 3000 │
                    └──────────────┘     └─────────────┘
```

## 📁 Estructura del Repositorio

```
pruebas-carga-estres/
│
├── main.py                              # Aplicación FastAPI principal con métricas
├── database.py                          # Configuración de conexión a PostgreSQL
├── models.py                            # Modelos SQLAlchemy (tabla juegos)
├── schemas.py                           # Esquemas Pydantic para validación
├── routers/
│   └── games.py                        # Endpoints CRUD con logging detallado
│
├── docker-compose.yml                   # Orquestación de servicios
├── Dockerfile                           # Imagen Docker de la API
├── Dockerfile_postgres                  # Imagen PostgreSQL con init.sql
├── init.sql                             # Script de creación de BD y datos iniciales
├── prometheus.yml                       # Configuración de Prometheus
├── requirements.txt                     # Dependencias Python
│
├── Test/
│   ├── prueba_carga_exitosa.js         # Prueba de carga (100 usuarios)
│   ├── prueba_estres_fallo.js          # Prueba de estrés (400 usuarios)
│   └── resultados_completos_*/          # Resultados de ejecuciones
│       ├── results_carga_exitosa.json
│       ├── results_estres_fallo.json
│       ├── ANALISIS_COMPARATIVO.md      # Análisis de resultados
│       └── GUIA_USO_INFORME.md          # Guía para el informe
│
├── scripts/
│   ├── generar_datos_prueba.py         # Script para poblar la BD
│   └── ejecutar_pruebas.sh             # Automatización de pruebas
│
├── ejecutar_pruebas_completas.sh        # Script principal de ejecución
└── README.md                            # Este archivo
```

## 🚀 Instalación y Ejecución

### Prerrequisitos

- Docker y Docker Compose
- Git

### Pasos de Instalación

1. **Clonar el repositorio**
```bash
git clone <tu-repositorio>
cd pruebas-carga-estres
```

2. **Iniciar todos los servicios**
```bash
docker compose up -d
```

Esto inicia:
- PostgreSQL en puerto 5432
- FastAPI en puerto 8000  
- Prometheus en puerto 9090
- Grafana en puerto 3000

3. **Verificar que la API esté funcionando**
```bash
curl http://localhost:8000/health
```

Salida esperada:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-29T...",
  "database": "connected",
  "games_count": 5
}
```

4. **Acceder a la documentación interactiva**
```
http://localhost:8000/docs
```

## 🧪 Ejecución de Pruebas

### Opción 1: Script Automatizado (Recomendado)

Ejecuta ambas pruebas y genera toda la documentación automáticamente:

```bash
chmod +x ejecutar_pruebas_completas.sh
./ejecutar_pruebas_completas.sh
```

Este script:
- ✅ Verifica que los servicios estén activos
- ✅ Ejecuta la prueba de carga (100 usuarios, 6 minutos)
- ✅ Ejecuta la prueba de estrés (400 usuarios, 6 minutos)
- ✅ Recopila logs de la API
- ✅ Genera `ANALISIS_COMPARATIVO.md` con métricas
- ✅ Genera `GUIA_USO_INFORME.md` con instrucciones

Resultados en: `Test/resultados_completos_TIMESTAMP/`

### Opción 2: Ejecución Manual

**Prueba de carga (100 usuarios):**
```bash
docker run --rm -v $(pwd)/Test:/Test --network pruebas-carga-estres_default \
  grafana/k6:latest run /Test/prueba_carga_exitosa.js
```

**Prueba de estrés (400 usuarios):**
```bash
docker run --rm -v $(pwd)/Test:/Test --network pruebas-carga-estres_default \
  grafana/k6:latest run /Test/prueba_estres_fallo.js
```

## 📊 Descripción de las Pruebas

### Prueba 1: Carga Normal (100 usuarios)

**Objetivo:** Validar el comportamiento del sistema bajo carga esperada en producción.

**Configuración:**
- Duración: 6 minutos
- Usuarios: 0 → 20 → 50 → 100 → 100 → 0
- Sleep time: 1-2 segundos (comportamiento realista)
- SLA: p95 < 1000ms, avg < 500ms, errores < 5%

**Resultado esperado:** ✅ Todas las métricas dentro de umbrales

### Prueba 2: Estrés Extremo (400 usuarios)

**Objetivo:** Identificar el punto de quiebre del sistema.

**Configuración:**
- Duración: 6 minutos
- Usuarios: 0 → 50 → 150 → 250 → 400 → 400 → 0
- Sleep time: 0.1-0.2 segundos (muy agresivo)
- Batch: 10 (máxima concurrencia)
- Timeouts cortos: 5-10s

**Resultado esperado:** ❌ Fallan umbrales, alta tasa de errores, latencia elevada

## 📡 Endpoints de la API

### CRUD de Juegos

| Método | Endpoint | Descripción | Respuesta |
|--------|----------|-------------|-----------|
| GET | `/games/` | Obtener todos los juegos | 200 - Lista de juegos |
| GET | `/games/{id}` | Obtener juego por ID | 200 - Juego / 404 - No encontrado |
| POST | `/games/` | Crear nuevo juego | 201 - Juego creado |
| PUT | `/games/{id}` | Actualizar juego | 200 - Juego actualizado / 404 |
| DELETE | `/games/{id}` | Eliminar juego | 200 - Confirmación / 404 |

### Monitoreo

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/health` | Estado de salud (API + BD) |
| GET | `/metrics` | Métricas de Prometheus |
| GET | `/` | Información de la API |

### Ejemplo de Datos

**Crear un juego:**
```bash
curl -X POST http://localhost:8000/games/ \
  -H "Content-Type: application/json" \
  -d '{
    "nombre": "Elden Ring",
    "genero": "RPG",
    "plataforma": "PC",
    "fecha_lanzamiento": "2022-02-25",
    "precio": 59.99
  }'
```

**Obtener todos los juegos:**
```bash
curl http://localhost:8000/games/
```

## 📈 Métricas y Monitoreo

### Acceso a Servicios

| Servicio | URL | Credenciales |
|----------|-----|--------------|
| API Docs | http://localhost:8000/docs | - |
| Health Check | http://localhost:8000/health | - |
| Prometheus | http://localhost:9090 | - |
| Grafana | http://localhost:3000 | admin / prom_pass |

### Métricas Personalizadas

El sistema recopila:
- **api_requests_total**: Total de requests por método/endpoint/status
- **api_request_duration_seconds**: Duración de requests
- **api_active_requests**: Requests activas en tiempo real
- **database_operations_total**: Operaciones en la BD
- **api_errors_total**: Total de errores por tipo
- **games_operations_total**: Operaciones CRUD específicas de juegos

### Análisis de Resultados

Los archivos JSON generados contienen:
- Tiempos de respuesta (avg, min, max, p90, p95, p99)
- Throughput (requests/segundo)
- Tasa de errores
- Métricas personalizadas por operación CRUD
- Duración total y número de iteraciones

**Extraer métricas clave:**
```bash
# Ver resumen de HTTP
cat Test/resultados_completos_*/results_carga_exitosa.json | jq '.metrics.http_req_duration.values'

# Ver tasa de errores
cat Test/resultados_completos_*/results_carga_exitosa.json | jq '.metrics.http_req_failed.values'
```

## 🔧 Scripts de Utilidad

### Generar Datos de Prueba

```bash
cd scripts
DATABASE_URL=postgresql://admin:pisaconpina@localhost:5432/juegosdb \
python generar_datos_prueba.py
```

Genera 50-100 juegos con datos realistas para pruebas más robustas.

### Ver Logs de la API

```bash
# Logs en tiempo real
docker logs -f fastapi_api

# Últimas 100 líneas
docker logs fastapi_api --tail 100
```

### Acceder a la Base de Datos

```bash
docker exec -it postgres_juegos psql -U admin -d juegosdb
```

Comandos útiles en psql:
```sql
-- Ver todos los juegos
SELECT * FROM juegos;

-- Contar juegos por género
SELECT genero, COUNT(*) FROM juegos GROUP BY genero;

-- Precio promedio
SELECT AVG(precio) FROM juegos;
```

## 📝 Generación del Informe

### Documentos Generados

Después de ejecutar las pruebas completas, encontrarás en `Test/resultados_completos_TIMESTAMP/`:

1. **ANALISIS_COMPARATIVO.md**
   - Comparación de ambas pruebas
   - Métricas clave extraídas
   - Interpretación de resultados
   - Observaciones sobre el comportamiento

2. **GUIA_USO_INFORME.md**
   - Estructura sugerida del informe PDF
   - Plantillas de gráficos
   - Comandos para extraer datos
   - Código Python para visualizaciones
   - Checklist completo

### Contenido Sugerido del Informe

1. **Introducción**
   - Descripción del sistema
   - Objetivos de las pruebas
   - Tecnologías utilizadas

2. **Arquitectura del Sistema**
   - Diagrama de componentes
   - Descripción de endpoints
   - Configuración de base de datos

3. **Metodología de Pruebas**
   - Herramienta utilizada (K6)
   - Escenarios de prueba
   - Configuración de parámetros

4. **Resultados - Prueba de Carga**
   - Configuración
   - Métricas obtenidas
   - Gráficos de rendimiento
   - Análisis

5. **Resultados - Prueba de Estrés**
   - Configuración
   - Punto de quiebre identificado
   - Gráficos comparativos
   - Análisis de fallos

6. **Comparación y Análisis**
   - Tabla comparativa
   - Observaciones clave
   - Cumplimiento de SLA

7. **Conclusiones**
   - Capacidad del sistema
   - Cuellos de botella
   - Recomendaciones

8. **Referencias**
   - Documentación técnica
   - Enlaces a repositorio

## 🛠️ Tecnologías Utilizadas

| Componente | Tecnología | Versión |
|------------|------------|---------|
| Framework Web | FastAPI | 0.121.3 |
| Base de Datos | PostgreSQL | 17 |
| ORM | SQLAlchemy | 2.0.44 |
| Validación | Pydantic | 2.10.5 |
| Métricas | Prometheus | Latest |
| Visualización | Grafana | Latest |
| Pruebas | Grafana K6 | Latest |
| Contenedores | Docker | Latest |

## 🐛 Solución de Problemas

### Error: Puerto 5432 ya en uso

```bash
# Detener servicios y limpiar
docker compose down
sudo lsof -i :5432
# Matar proceso si es necesario
sudo kill -9 <PID>
docker compose up -d
```

### Error: API no responde

```bash
# Ver logs
docker logs fastapi_api

# Reiniciar solo la API
docker compose restart api

# Health check
curl http://localhost:8000/health
```

### Error: K6 no puede conectarse

Verifica que estés usando la red correcta de Docker:
```bash
docker network ls
# Usar: pruebas-carga-estres_default
```

En el script de K6, usa:
```javascript
const BASE_URL = 'http://fastapi_api:8000';
```

## 📦 Entregables del Proyecto

### 1. Repositorio Git

✅ **Código fuente comentado:**
- `main.py` - Aplicación principal con logging y métricas
- `routers/games.py` - Endpoints CRUD con documentación
- `models.py`, `schemas.py`, `database.py` - Capa de datos

✅ **Script de base de datos:**
- `init.sql` - Creación de tabla y datos iniciales
- `docker-compose.yml` - Configuración completa de servicios

✅ **Plan de pruebas (K6):**
- `Test/prueba_carga_exitosa.js` - Prueba de carga
- `Test/prueba_estres_fallo.js` - Prueba de estrés

### 2. Informe PDF

Utiliza los documentos generados en `Test/resultados_completos_*/`:
- `ANALISIS_COMPARATIVO.md` - Análisis técnico
- `GUIA_USO_INFORME.md` - Guía para redacción
- Archivos JSON con métricas detalladas

## 👥 Autor

[Tu nombre]  
Curso ICC735-1: PRUEBAS DE SOFTWARE  
[Tu institución]  
Noviembre 2025

---

## 📚 Referencias

- [Documentación FastAPI](https://fastapi.tiangolo.com/)
- [Documentación K6](https://k6.io/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Prometheus Metrics](https://prometheus.io/docs/concepts/metric_types/)
- [Docker Compose](https://docs.docker.com/compose/)

---

**Nota:** Este proyecto cumple con los requisitos del curso ICC735-1 para pruebas de carga y estrés sobre una API REST con persistencia en base de datos.
