#!/bin/bash

# ============================================================================
# Script para ejecutar todas las pruebas de carga y estrés
# ============================================================================

echo "=================================================="
echo "🚀 PRUEBAS DE CARGA Y ESTRÉS - API DE JUEGOS"
echo "=================================================="
echo ""

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Verificar que Docker esté corriendo
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}❌ Error: Docker no está corriendo${NC}"
    echo "Por favor, inicia Docker y vuelve a intentar"
    exit 1
fi

echo -e "${GREEN}✅ Docker está corriendo${NC}"

# ============================================================================
# PASO 1: Iniciar servicios
# ============================================================================

echo ""
echo "=================================================="
echo "📦 PASO 1: Iniciando servicios Docker"
echo "=================================================="

docker-compose down 2>/dev/null
docker-compose up -d

echo -e "${YELLOW}Esperando que los servicios estén listos...${NC}"
sleep 10

# Verificar que la API esté respondiendo
MAX_RETRIES=30
RETRY=0

while [ $RETRY -lt $MAX_RETRIES ]; do
    if curl -s http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}✅ API está lista${NC}"
        break
    fi
    
    RETRY=$((RETRY+1))
    echo "Intento $RETRY/$MAX_RETRIES..."
    sleep 2
done

if [ $RETRY -eq $MAX_RETRIES ]; then
    echo -e "${RED}❌ Error: La API no responde después de $MAX_RETRIES intentos${NC}"
    echo "Logs de la API:"
    docker logs fastapi_api
    exit 1
fi

# ============================================================================
# PASO 2: Generar datos de prueba
# ============================================================================

echo ""
echo "=================================================="
echo "📝 PASO 2: Generando datos de prueba"
echo "=================================================="

# Verificar si Python está disponible
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
elif command -v python &> /dev/null; then
    PYTHON_CMD=python
else
    echo -e "${RED}❌ Error: Python no está instalado${NC}"
    exit 1
fi

# Generar 100 juegos de prueba
echo "Generando 100 juegos de prueba..."
DATABASE_URL="postgresql://admin:pisaconpina@localhost:5432/juegosdb" \
    $PYTHON_CMD scripts/generar_datos_prueba.py <<EOF
2
EOF

# ============================================================================
# PASO 3: Verificar estado del sistema
# ============================================================================

echo ""
echo "=================================================="
echo "🔍 PASO 3: Verificando estado del sistema"
echo "=================================================="

# Health check
HEALTH=$(curl -s http://localhost:8000/health)
echo "Health Check: $HEALTH"

# Verificar Prometheus
if curl -s http://localhost:9090/-/healthy > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Prometheus está listo${NC}"
else
    echo -e "${YELLOW}⚠️  Prometheus no responde (puede no afectar las pruebas)${NC}"
fi

# Verificar Grafana
if curl -s http://localhost:3000/api/health > /dev/null 2>&1; then
    echo -e "${GREEN}✅ Grafana está listo en http://localhost:3000${NC}"
    echo "   Usuario: admin | Contraseña: prom_pass"
else
    echo -e "${YELLOW}⚠️  Grafana no responde${NC}"
fi

# ============================================================================
# PASO 4: Ejecutar pruebas K6
# ============================================================================

echo ""
echo "=================================================="
echo "🧪 PASO 4: Ejecutando pruebas con K6"
echo "=================================================="
echo ""
echo -e "${YELLOW}⏰ DURACIÓN ESTIMADA: ~45 minutos${NC}"
echo ""
echo "Escenarios que se ejecutarán:"
echo "  1. Carga Normal (100 usuarios) - 10 minutos"
echo "  2. Estrés Alto (hasta 300 usuarios) - 15 minutos"
echo "  3. Prueba de Pico - 4 minutos"
echo ""

read -p "¿Deseas continuar con las pruebas? (s/n): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[SsYy]$ ]]; then
    echo -e "${YELLOW}Pruebas canceladas por el usuario${NC}"
    exit 0
fi

# Crear directorio para resultados
RESULTS_DIR="Test/results_$(date +%Y%m%d_%H%M%S)"
mkdir -p "$RESULTS_DIR"

echo ""
echo -e "${GREEN}Iniciando pruebas K6...${NC}"
echo "Los resultados se guardarán en: $RESULTS_DIR"
echo ""

# Ejecutar K6
docker run --rm -i \
  --network host \
  grafana/k6:latest run \
  --out "json=$RESULTS_DIR/results.json" \
  - < Test/load_test_completo.js 2>&1 | tee "$RESULTS_DIR/k6_output.log"

K6_EXIT_CODE=${PIPESTATUS[0]}

# ============================================================================
# PASO 5: Recopilar resultados
# ============================================================================

echo ""
echo "=================================================="
echo "📊 PASO 5: Recopilando resultados"
echo "=================================================="

# Copiar logs de la API
echo "Copiando logs de la API..."
docker logs fastapi_api > "$RESULTS_DIR/api_logs.txt" 2>&1

if [ -f "api_performance.log" ]; then
    cp api_performance.log "$RESULTS_DIR/"
fi

# Exportar métricas de Prometheus (últimas 1 hora)
echo "Exportando métricas de Prometheus..."
curl -s "http://localhost:9090/api/v1/query?query=http_request_duration_seconds_bucket" \
    > "$RESULTS_DIR/prometheus_metrics.json"

# Crear resumen
cat > "$RESULTS_DIR/RESUMEN.txt" << RESUMEN
================================================
RESUMEN DE PRUEBAS DE CARGA Y ESTRÉS
================================================

Fecha y hora: $(date)
Host: $(hostname)

ARCHIVOS GENERADOS:
- results.json: Resultados detallados de K6 en formato JSON
- k6_output.log: Salida completa de K6
- api_logs.txt: Logs del contenedor de la API
- api_performance.log: Logs de rendimiento de la aplicación
- prometheus_metrics.json: Métricas exportadas de Prometheus

SERVICIOS:
- API: http://localhost:8000
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

PRÓXIMOS PASOS:
1. Revisar los resultados en results.json
2. Analizar los logs en api_performance.log
3. Ver gráficos en Grafana
4. Completar el informe con los datos obtenidos

COMANDO PARA ANÁLISIS RÁPIDO:
cat results.json | jq '.metrics | with_entries(select(.key | contains("http")))'

================================================
RESUMEN

echo -e "${GREEN}✅ Resultados guardados en: $RESULTS_DIR${NC}"

# ============================================================================
# PASO 6: Mostrar resumen
# ============================================================================

echo ""
echo "=================================================="
echo "📈 RESUMEN RÁPIDO"
echo "=================================================="

if [ $K6_EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}✅ Pruebas completadas exitosamente${NC}"
else
    echo -e "${YELLOW}⚠️  Pruebas completadas con advertencias (código: $K6_EXIT_CODE)${NC}"
fi

# Mostrar estadísticas básicas si jq está disponible
if command -v jq &> /dev/null; then
    echo ""
    echo "Extrayendo métricas principales..."
    
    # Requests totales
    TOTAL_REQS=$(cat "$RESULTS_DIR/results.json" | jq -r '.metrics.http_reqs.values.count' 2>/dev/null || echo "N/A")
    echo "Total de requests: $TOTAL_REQS"
    
    # Tasa de errores
    ERROR_RATE=$(cat "$RESULTS_DIR/results.json" | jq -r '.metrics.http_req_failed.values.rate' 2>/dev/null || echo "N/A")
    if [ "$ERROR_RATE" != "N/A" ]; then
        ERROR_PERCENT=$(echo "$ERROR_RATE * 100" | bc -l 2>/dev/null || echo "N/A")
        echo "Tasa de errores: ${ERROR_PERCENT}%"
    fi
    
    # Tiempo de respuesta promedio
    AVG_DURATION=$(cat "$RESULTS_DIR/results.json" | jq -r '.metrics.http_req_duration.values.avg' 2>/dev/null || echo "N/A")
    echo "Tiempo de respuesta promedio: ${AVG_DURATION}ms"
fi

# ============================================================================
# INFORMACIÓN ADICIONAL
# ============================================================================

echo ""
echo "=================================================="
echo "📚 INFORMACIÓN ADICIONAL"
echo "=================================================="
echo ""
echo "Acceso a los servicios:"
echo "  • API Docs: http://localhost:8000/docs"
echo "  • Métricas: http://localhost:8000/metrics"
echo "  • Grafana: http://localhost:3000 (admin / prom_pass)"
echo "  • Prometheus: http://localhost:9090"
echo ""
echo "Para detener los servicios:"
echo "  docker-compose down"
echo ""
echo "Para ver logs en tiempo real:"
echo "  docker-compose logs -f api"
echo ""
echo "Archivos importantes:"
echo "  • Resultados: $RESULTS_DIR/"
echo "  • Guía del informe: INFORME_GUIA.md"
echo "  • Script de pruebas: Test/load_test_completo.js"
echo ""
echo -e "${GREEN}¡Pruebas completadas! Ahora puedes empezar con tu informe.${NC}"
echo "Consulta INFORME_GUIA.md para la estructura completa."
echo ""
