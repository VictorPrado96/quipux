# Seismic Monitor — Quipux Technical Assessment

Pipeline de monitoreo de eventos sísmicos en tiempo real usando USGS, MongoDB, FastAPI y Airflow.

## Arquitectura
USGS API → Ingesta (APScheduler) → MongoDB → FastAPI → Cliente

## Servicios

| Servicio | Puerto | Descripción |
|----------|--------|-------------|
| FastAPI  | 8000   | API REST + ingesta cada 3 min |
| MongoDB  | 27017  | Base de datos principal |
| Airflow  | 8080   | Orquestación de reportes horarios |

## Requisitos

- Docker Desktop instalado y corriendo
- Puertos 8000, 8080 y 27017 disponibles

## Ejecución

```bash
# Clonar el repositorio
git clone https://github.com/andyvick96/quipux.git
cd quipux

# Crear archivo de variables de entorno
cp .env.example .env

# Levantar todos los servicios
docker compose up --build
```

La API estará disponible en http://localhost:8000  
La interfaz de Airflow estará en http://localhost:8080 (admin/admin)

## Variables de entorno

| Variable | Descripción | Valor por defecto |
|----------|-------------|-------------------|
| MONGO_URI | URI de conexión a MongoDB | mongodb://mongo:27017 |
| MONGO_DB | Nombre de la base de datos | seismic_db |
| USGS_API_URL | URL de la API pública USGS | https://earthquake.usgs.gov/... |
| FETCH_INTERVAL_MINUTES | Intervalo de ingesta en minutos | 3 |
| API_HOST | Host del servidor FastAPI | 0.0.0.0 |
| API_PORT | Puerto del servidor FastAPI | 8000 |

## Endpoints

### GET /earthquakes
Lista eventos sísmicos con filtros opcionales.

**Query params:**
- `min_magnitude` / `max_magnitude` — rango de magnitud
- `start_time` / `end_time` — rango de fechas
- `location` — búsqueda por ubicación (texto parcial)
- `page` / `page_size` — paginación
- `order_by` / `order_dir` — ordenamiento

### GET /metrics
Lista métricas agregadas por ventana horaria.

**Query params:**
- `window` — ventana específica (ej: `2026-06-28T17`)
- `page` / `page_size` — paginación

### GET /reports
Lista reportes horarios generados por Airflow.

**Query params:**
- `start_date` / `end_date` — rango de fechas
- `page` / `page_size` — paginación

Documentación interactiva completa: http://localhost:8000/docs

## Colecciones MongoDB

### earthquakes
Almacena eventos sísmicos individuales. Índices en `event_id` (único), `event_time` y `magnitude`.

### metrics
Métricas agregadas por ventana horaria. Índice único en `window`.

### hourly_reports
Reportes consolidados generados por Airflow. Índice único en `report_date`.

## Decisiones de diseño

- **Upsert con `$setOnInsert`** para evitar duplicados sin lanzar excepciones.
- **APScheduler** integrado en FastAPI para simplificar el despliegue (un solo contenedor para API + ingesta).
- **SequentialExecutor + SQLite** en Airflow para entorno de desarrollo sin dependencias adicionales.
- **Motor (async)** para todas las operaciones MongoDB, compatible con el event loop de FastAPI.

## Airflow DAG

El DAG `hourly_seismic_report` se ejecuta cada hora y realiza 3 pasos:
1. `read_events` — lee eventos de la ventana horaria actual
2. `generate_report` — calcula totales, promedios y top ubicaciones
3. `persist_report` — guarda el reporte en `hourly_reports`

Acceso: http://localhost:8080 con credenciales `admin` / `admin`