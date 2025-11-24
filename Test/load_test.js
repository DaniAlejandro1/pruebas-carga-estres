import http from 'k6/http';
import { check, sleep, group } from 'k6';
import { SharedArray } from 'k6/data';

const payload = JSON.stringify({
  nombre: 'JuegoPruebaK6',
  descripcion: 'Juego creado para prueba de estres',
  fecha_lanzamiento: '2025-11-24',
  desarrollador: 'K6 Labs',
});

export const options = {
  ext: {
    prometheus: {
      url: 'http://localhost:9090/api/v1/write', 
    },
  },
  
  stages: [
    { duration: '30s', target: 10 }, 
    { duration: '2m', target: 50 }, 
    { duration: '30s', target: 100 }, 
    { duration: '30s', target: 0 }, 
  ],
  thresholds: {
    http_req_duration: ['p(95)<500'], 
    http_req_failed: ['rate<0.01'], 
  },
};

export default function () {
  const base_url = 'http://host.docker.internal:8000';

  group('01. GET - Listar Juegos (Carga de Lectura)', function () {
    const res = http.get(`${base_url}/games`);
    check(res, {
      'status is 200 (GET /games)': (r) => r.status === 200,
    });
    sleep(0.5); 
  });
  
  group('02. POST - Crear un Juego (Carga de Escritura)', function () {
    const unique_name = `JuegoPrueba-${__VU}-${__ITER}`; 

    const dynamic_payload = JSON.stringify({
      nombre: unique_name,
      genero: 'Aventura',
      plataforma: 'PC',
      fecha_lanzamiento: '2025-01-01', 
      precio: 19.99,
    });

    const res = http.post('http://host.docker.internal:8000/games/', dynamic_payload, {
      headers: { 'Content-Type': 'application/json' },
    });

    check(res, {
      'status is 201 (POST /games)': (r) => r.status === 201, 
      'body contains id': (r) => r.json() && r.json().id != null,
    });
    sleep(0.5);
    });
}