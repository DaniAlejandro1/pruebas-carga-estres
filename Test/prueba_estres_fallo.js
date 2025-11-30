/**
 * PRUEBA DE ESTRÉS - ESCENARIO DE FALLO
 * 
 * Objetivo: Demostrar el punto de quiebre del sistema
 * Configuración: Carga agresiva hasta 400 usuarios con tiempo de espera mínimo
 * Expectativa: Sistema falla, > 10% errores, latencia alta
 */

import http from 'k6/http';
import { check, sleep } from 'k6';
import { Counter, Rate, Trend } from 'k6/metrics';

const BASE_URL = 'http://fastapi_api:8000';

// Métricas personalizadas
const operacionesExitosas = new Counter('operaciones_exitosas');
const operacionesFallidas = new Counter('operaciones_fallidas');
const errorRateGET = new Rate('error_rate_get');
const errorRatePOST = new Rate('error_rate_post');
const errorRatePUT = new Rate('error_rate_put');
const errorRateDELETE = new Rate('error_rate_delete');
const durationGET = new Trend('duration_get');
const durationPOST = new Trend('duration_post');
const durationPUT = new Trend('duration_put');
const durationDELETE = new Trend('duration_delete');

export const options = {
  stages: [
    { duration: '30s', target: 50 },    // Inicio rápido
    { duration: '1m', target: 150 },    // Escalada agresiva
    { duration: '1m', target: 250 },    // Zona crítica
    { duration: '1m', target: 400 },    // Sobrecarga extrema
    { duration: '2m', target: 400 },    // Mantener presión máxima
    { duration: '30s', target: 0 },     // Enfriamiento
  ],
  // Configuración agresiva para forzar fallos
  batch: 10,  // Más requests simultáneos
  // Umbrales que esperamos fallar
  thresholds: {
    'http_req_duration': ['p(95)<1000', 'avg<500'],  // Esperamos fallar
    'http_req_failed': ['rate<0.05'],                 // Esperamos fallar
    'http_reqs': ['rate>100'],                        // Esperamos fallar
  },
};

const params = {
  headers: { 'Content-Type': 'application/json' },
  timeout: '10s',  // Timeout más corto para detectar problemas rápido
};

export default function() {
  // GET - Listar todos los juegos
  let response = http.get(`${BASE_URL}/games/`, { timeout: '5s' });
  let success = response.status === 200;
  
  durationGET.add(response.timings.duration);
  errorRateGET.add(!success);
  
  check(response, {
    'GET /games/ status 200': (r) => r.status === 200,
  }) ? operacionesExitosas.add(1) : operacionesFallidas.add(1);
  
  // Tiempo de espera muy corto para aumentar presión
  sleep(0.1);
  
  // POST - Crear juego
  const nuevoJuego = {
    nombre: `Stress Test ${Date.now()}-${__VU}-${__ITER}`,
    genero: "Acción",
    plataforma: "PC",
    fecha_lanzamiento: "2025-01-15",
    precio: 59.99
  };
  
  response = http.post(`${BASE_URL}/games/`, JSON.stringify(nuevoJuego), params);
  success = response.status === 200;
  
  durationPOST.add(response.timings.duration);
  errorRatePOST.add(!success);
  
  let juegoId = null;
  if (check(response, {
    'POST /games/ status 200': (r) => r.status === 200,
  })) {
    operacionesExitosas.add(1);
    try {
      juegoId = response.json().id;
    } catch (e) {
      // Ignorar errores de parsing
    }
  } else {
    operacionesFallidas.add(1);
  }
  
  sleep(0.1);
  
  if (juegoId) {
    // GET específico
    response = http.get(`${BASE_URL}/games/${juegoId}`, { timeout: '5s' });
    success = response.status === 200;
    
    durationGET.add(response.timings.duration);
    errorRateGET.add(!success);
    
    check(response, {
      'GET /games/{id} status 200': (r) => r.status === 200,
    }) ? operacionesExitosas.add(1) : operacionesFallidas.add(1);
    
    sleep(0.1);
    
    // PUT - Actualizar
    const juegoActualizado = {
      nombre: `Updated Stress ${Date.now()}`,
      genero: "RPG",
      plataforma: "PS5",
      fecha_lanzamiento: "2025-06-01",
      precio: 69.99
    };
    
    response = http.put(`${BASE_URL}/games/${juegoId}`, JSON.stringify(juegoActualizado), params);
    success = response.status === 200;
    
    durationPUT.add(response.timings.duration);
    errorRatePUT.add(!success);
    
    check(response, {
      'PUT /games/{id} status 200': (r) => r.status === 200,
    }) ? operacionesExitosas.add(1) : operacionesFallidas.add(1);
    
    sleep(0.1);
    
    // DELETE
    response = http.del(`${BASE_URL}/games/${juegoId}`, { timeout: '5s' });
    success = response.status === 200;
    
    durationDELETE.add(response.timings.duration);
    errorRateDELETE.add(!success);
    
    check(response, {
      'DELETE /games/{id} status 200': (r) => r.status === 200,
    }) ? operacionesExitosas.add(1) : operacionesFallidas.add(1);
  }
  
  // Mínimo tiempo de espera para maximizar presión
  sleep(0.2);
}

export function handleSummary(data) {
  return {
    'stdout': textSummary(data),
    'results_estres_fallo.json': JSON.stringify(data, null, 2),
  };
}

function textSummary(data) {
  let summary = '\n\n=== PRUEBA DE ESTRÉS (FALLO) - RESULTADOS ===\n';
  
  if (data.metrics && data.metrics.http_reqs && data.metrics.http_reqs.values) {
    summary += `\n📊 Requests Totales: ${data.metrics.http_reqs.values.count || 0}\n`;
    summary += `   Throughput: ${(data.metrics.http_reqs.values.rate || 0).toFixed(2)} req/s\n`;
  }
  
  if (data.metrics && data.metrics.http_req_duration && data.metrics.http_req_duration.values) {
    const values = data.metrics.http_req_duration.values;
    summary += `\n⏱️  Tiempos de Respuesta:\n`;
    summary += `   Promedio: ${(values.avg || 0).toFixed(2)}ms\n`;
    summary += `   Mínimo: ${(values.min || 0).toFixed(2)}ms\n`;
    summary += `   Máximo: ${(values.max || 0).toFixed(2)}ms\n`;
    summary += `   P95: ${(values['p(95)'] || 0).toFixed(2)}ms\n`;
    summary += `   P99: ${(values['p(99)'] || 0).toFixed(2)}ms\n`;
  }
  
  if (data.metrics && data.metrics.http_req_failed && data.metrics.http_req_failed.values) {
    const rate = (data.metrics.http_req_failed.values.rate || 0) * 100;
    summary += `\n❌ Tasa de Errores: ${rate.toFixed(2)}%\n`;
  }
  
  if (data.metrics && data.metrics.operaciones_exitosas) {
    summary += `\n✅ Operaciones Exitosas: ${data.metrics.operaciones_exitosas.values.count || 0}\n`;
  }
  
  if (data.metrics && data.metrics.operaciones_fallidas) {
    summary += `❌ Operaciones Fallidas: ${data.metrics.operaciones_fallidas.values.count || 0}\n`;
  }
  
  summary += '\n⚠️  ANÁLISIS: Sistema bajo estrés extremo\n';
  summary += '   El sistema ha alcanzado su punto de quiebre\n';
  summary += '\n===========================================\n\n';
  return summary;
}
