# Pitstop — Documentación Técnica Completa

> Versión: 0.1.0 · Fecha: 2026-04-19

---

## Índice

1. [Visión general](#1-visión-general)
2. [Arquitectura](#2-arquitectura)
3. [Estructura de directorios](#3-estructura-de-directorios)
4. [Configuración](#4-configuración)
5. [Base de datos y migraciones](#5-base-de-datos-y-migraciones)
6. [Modelos de dominio](#6-modelos-de-dominio)
7. [Referencia de endpoints](#7-referencia-de-endpoints)
   - [Health](#71-health)
   - [Input Sources](#72-input-sources)
   - [Jobs](#73-jobs)
   - [Hot Folders](#74-hot-folders)
   - [Archival](#75-archival)
   - [Preflight Profiles y Action Lists](#76-preflight-profiles-y-action-lists)
   - [Ejecución de Preflight](#77-ejecución-de-preflight)
   - [Job Ticket](#78-job-ticket)
   - [Correcciones](#79-correcciones)
   - [Reglas de Routing](#710-reglas-de-routing)
   - [Transformaciones PDF](#711-transformaciones-pdf)
   - [Bookmarks](#712-bookmarks)
   - [Catálogo de operaciones](#713-catálogo-de-operaciones)
8. [Flujos de trabajo](#8-flujos-de-trabajo)
   - [Flujo de ingesta (polling)](#81-flujo-de-ingesta-polling)
   - [Flujo preflight + corrección](#82-flujo-preflight--corrección)
   - [Flujo de transformación PDF](#83-flujo-de-transformación-pdf)
   - [Flujo de routing](#84-flujo-de-routing)
9. [Frontend — páginas y componentes](#9-frontend--páginas-y-componentes)
10. [Servicios de aplicación](#10-servicios-de-aplicación)
11. [Motor pikepdf (infraestructura)](#11-motor-pikepdf-infraestructura)

---

## 1. Visión general

Pitstop es un servidor de automatización de flujos de trabajo para producción gráfica / preimpresión. Recibe ficheros PDF desde múltiples fuentes (FTP, e-mail, carpetas calientes), los valida mediante perfiles Preflight, aplica correcciones automáticas, los enruta según reglas configurables y les aplica transformaciones PDF (aplanar, partir, unir, superponer, comprimir, etc.).

**Stack tecnológico**

| Capa | Tecnología |
|------|-----------|
| Backend API | Python 3.12, FastAPI, Uvicorn |
| ORM / BD | SQLAlchemy 2.x + Alembic, PostgreSQL |
| Motor PDF | pikepdf 9.x (basado en libqpdf) |
| Frontend | React 19, TypeScript, Vite, TanStack Query v5 |
| Estilos | Tailwind CSS 4, shadcn/ui |
| Tests | pytest, httpx, pytest-cov (mínimo 80 %) |

---

## 2. Arquitectura

Pitstop sigue **Arquitectura Hexagonal** (Ports & Adapters):

```
┌─────────────────────────────────────────────────────────────────────┐
│  Entrypoints (API REST, CLI)                                        │
│    FastAPI routers → Schemas Pydantic → llaman a servicios          │
├─────────────────────────────────────────────────────────────────────┤
│  Application (casos de uso)                                         │
│    Services ← Ports (interfaces abstractas)                         │
├─────────────────────────────────────────────────────────────────────┤
│  Domain (núcleo puro)                                               │
│    Entidades, Value Objects, reglas de negocio sin dependencias     │
├─────────────────────────────────────────────────────────────────────┤
│  Infrastructure (implementaciones concretas)                        │
│    Repositorios SQLAlchemy, Motores pikepdf, Monitores de ficheros  │
└─────────────────────────────────────────────────────────────────────┘
```

**Regla de dependencias:** siempre hacia el interior.  
`Entrypoint → Application → Domain ← Infrastructure`

El frontend es una **SPA** que consume la API REST. En desarrollo usa un proxy Vite que redirige `/v1` a `http://localhost:8000`.

---

## 3. Estructura de directorios

```
Pitstop/
├── backend/
│   ├── src/pitstop/
│   │   ├── domain/
│   │   │   ├── entities.py          # Todas las entidades de dominio
│   │   │   └── constants.py
│   │   ├── application/
│   │   │   ├── services/
│   │   │   │   ├── job_orchestrator.py
│   │   │   │   ├── input_polling.py
│   │   │   │   ├── polling_scheduler.py
│   │   │   │   ├── preflight_service.py
│   │   │   │   ├── preflight_profile_service.py
│   │   │   │   ├── correction_service.py
│   │   │   │   ├── routing_service.py
│   │   │   │   ├── transformation_service.py
│   │   │   │   └── bookmark_service.py
│   │   │   └── ports/               # Interfaces abstractas (ABCs)
│   │   ├── infrastructure/
│   │   │   ├── config.py            # Settings (pydantic-settings, .env)
│   │   │   ├── input_monitor.py     # FileSystemInputMonitor
│   │   │   ├── engines/
│   │   │   │   ├── pikepdf_preflight.py
│   │   │   │   ├── pikepdf_correction.py
│   │   │   │   └── pikepdf_transform.py
│   │   │   ├── parsers/
│   │   │   │   └── jdf_ticket_parser.py
│   │   │   └── persistence/
│   │   │       ├── db.py
│   │   │       ├── models.py
│   │   │       ├── preflight_models.py
│   │   │       ├── correction_models.py
│   │   │       ├── transformation_models.py
│   │   │       ├── repositories.py
│   │   │       ├── preflight_repositories.py
│   │   │       ├── correction_repositories.py
│   │   │       └── transformation_repositories.py
│   │   └── entrypoints/api/v1/
│   │       ├── router.py            # Agrega todos los sub-routers
│   │       └── endpoints/
│   │           ├── health.py
│   │           ├── input_sources.py # Input Sources + Jobs
│   │           ├── hot_folders.py
│   │           ├── archival.py
│   │           ├── preflight.py
│   │           ├── correction.py
│   │           └── pdf_tools.py     # Transformaciones + Bookmarks
│   ├── alembic/versions/            # Migraciones numeradas
│   ├── tests/
│   └── pyproject.toml
│
└── frontend/
    ├── src/
    │   ├── api/                     # Hooks TanStack Query
    │   ├── pages/                   # Páginas React
    │   ├── components/              # Componentes reutilizables + shadcn/ui
    │   ├── types/api.ts             # Tipos TypeScript espejo de la API
    │   └── App.tsx                  # Definición de rutas
    ├── vite.config.ts
    └── package.json
```

---

## 4. Configuración

### Variables de entorno (backend)

Fichero: `backend/.env`

| Variable | Por defecto | Descripción |
|----------|-------------|-------------|
| `DATABASE_URL` | — | URL de conexión PostgreSQL (`postgresql+psycopg://user:pass@host/db`) |
| `ENVIRONMENT` | `development` | `development` / `test` / `production` |
| `DEBUG` | `false` | Activa modo debug de FastAPI |
| `API_HOST` | `127.0.0.1` | Host donde escucha Uvicorn |
| `API_PORT` | `8000` | Puerto de la API |
| `LOG_LEVEL` | `INFO` | Nivel de log (`DEBUG`, `INFO`, `WARNING`, `ERROR`) |
| `DATABASE_ECHO` | `false` | Loguear todas las sentencias SQL |
| `JOB_STATUS_WEBHOOK_URL` | `null` | URL para notificaciones de cambio de estado de Job |
| `JOB_STATUS_WEBHOOK_TIMEOUT_SECONDS` | `5` | Timeout del webhook |
| `INPUT_POLLING_SCHEDULER_ENABLED` | `false` | Activar el scheduler automático de polling |
| `INPUT_POLLING_SCHEDULER_TICK_SECONDS` | `10` | Intervalo de tick del scheduler |
| `DEFAULT_JOB_RETENTION_DAYS` | `30` | Días de retención en el historial de jobs |
| `CORRECTION_OUTPUT_DIR` | `C:\users\...\pitstop\salida` | Directorio de salida por defecto para correcciones |

### Frontend (Vite proxy)

`vite.config.ts` redirige todas las llamadas con prefijo `/v1` al backend en `http://localhost:8000`.  
En producción, configurar el servidor web (nginx, etc.) para hacer el mismo proxy.

---

## 5. Base de datos y migraciones

Motor: **PostgreSQL** (nunca SQLite en producción).  
ORM: SQLAlchemy 2.x con sesiones síncronas (el código asíncrono usa `asyncio.run` en los servicios).

### Migraciones Alembic

```bash
# Aplicar todas las migraciones
cd backend && alembic upgrade head

# Ver estado
alembic current
```

| Migración | Contenido |
|-----------|-----------|
| `0001_initial` | Jobs, InputSources, HotFolders, JobHistory |
| `0002_phase1_ingestion_models` | InputFileObservation, InputSourcePollingState |
| `0003_polling_runtime_state` | Estado runtime del scheduler |
| `0004_phase2_preflight_models` | PreflightProfile, ActionList, PreflightResult, ValidationIssue, JobTicket |
| `0005_phase3_correction_routing` | CorrectionResult, RoutingRule |
| `0006_phase4_transformation_bookmarks` | TransformationResult, PDFBookmark |

---

## 6. Modelos de dominio

### Enums

| Enum | Valores |
|------|---------|
| `JobStatus` | `PENDING`, `PROCESSING`, `COMPLETED`, `FAILED`, `CANCELLED` |
| `InputSourceType` | `FTP`, `EMAIL`, `HOTFOLDER` |
| `ValidationSeverity` | `ERROR`, `WARNING`, `INFO` |
| `PreflightResultStatus` | `PASSED`, `PASSED_WITH_WARNINGS`, `FAILED`, `ERROR` |
| `CorrectionStatus` | `SUCCESS`, `PARTIAL`, `FAILED`, `DRY_RUN` |
| `RoutingAction` | `MOVE_TO_PATH`, `RETRY`, `REJECT`, `NOTIFY` |
| `TransformationOperation` | `FLATTEN`, `SPLIT`, `MERGE`, `OVERLAY`, `ZIP`, `UNZIP`, `REPURPOSE` |
| `TransformationStatus` | `SUCCESS`, `FAILED`, `PARTIAL` |
| `SplitMode` | `BY_PAGE`, `BY_PAGE_RANGE`, `BY_BOOKMARK` |
| `OverlayPosition` | `TOP_LEFT`, `TOP_RIGHT`, `BOTTOM_LEFT`, `BOTTOM_RIGHT`, `CENTER` |

### InputSource

```
id                      UUID  (PK)
name                    str   — Nombre descriptivo
type                    InputSourceType
enabled                 bool  — Si se incluye en polling automático
priority                int   — 1–100 (mayor = más prioritario)
polling_interval_seconds int  — Segundos entre sondeos (mínimo 10)
retry_count             int   — Reintentos ante error (0–10)
config                  dict  — Parámetros de conexión (host, usuario, ruta, etc.)
created_at / updated_at datetime
```

### Job

```
id                UUID  (PK)
source_id         UUID | null  — FK a InputSource (null si creado manualmente)
source_type       InputSourceType
input_path        str   — Ruta completa al fichero en disco
filename          str   — Nombre del fichero
file_size_bytes   int | null
status            JobStatus
priority          int
error_message     str | null
metadata          dict
created_at        datetime
started_at        datetime | null
completed_at      datetime | null
```

**Máquina de estados del Job:**

```
PENDING ──► PROCESSING ──► COMPLETED
                       └──► FAILED
                       └──► CANCELLED
PENDING ─────────────────► CANCELLED
```

### HotFolder

```
id                   UUID
name                 str
input_path           str  — Carpeta vigilada
output_path          str  — Destino de ficheros procesados
archive_path         str | null
enabled              bool
priority             int
process_subfolders   bool
max_concurrent_jobs  int
created_at / updated_at datetime
```

### JobHistory

```
id               UUID
job_id           UUID (FK Job)
filename         str
source_type      InputSourceType
status           JobStatus  — Estado en el momento del archivo
destination_path str
archived_at      datetime | null
retention_until  datetime | null
metadata         dict
created_at       datetime
```

### PreflightProfile

```
id          UUID
name        str
description str
rules       dict  — Reglas de validación (min_resolution, max_pdf_version, ...)
version     int   — Incrementa con cada actualización
created_at / updated_at datetime
```

### ActionList

```
id         UUID
name       str
actions    list[dict]  — Lista de acciones de corrección
version    int
created_at datetime
```

### PreflightResult

```
id         UUID
job_id     UUID (FK Job)
profile_id UUID (FK PreflightProfile)
status     PreflightResultStatus
duration_ms int | null
metadata   dict
issues     list[ValidationIssue]
created_at datetime
```

### ValidationIssue

```
id          UUID
result_id   UUID (FK PreflightResult)
severity    ValidationSeverity
code        str  — e.g. "FONT_NOT_EMBEDDED", "LOW_RESOLUTION"
message     str
page_number int | null
details     dict
```

### JobTicket

```
id         UUID
job_id     UUID (FK Job)
variables  dict  — Variables JDF parseadas
raw_xml    str   — XML original
parsed_at  datetime
```

### CorrectionResult

```
id               UUID
job_id           UUID (FK Job)
action_list_id   UUID (FK ActionList)
status           CorrectionStatus
changes_applied  int
output_file_path str | null  — null en dry-run
is_dry_run       bool
error_message    str | null
duration_ms      int
created_at / updated_at datetime
```

### RoutingRule

```
id          UUID
name        str
condition   dict  — e.g. {"field": "preflight_status", "operator": "==", "value": "FAILED"}
action      RoutingAction
destination str  — Ruta destino o nombre de handler
priority    int  — Orden de evaluación (mayor = antes)
enabled     bool
created_at / updated_at datetime
```

### TransformationResult

```
id           UUID
job_id       UUID (FK Job)
operation    TransformationOperation
status       TransformationStatus
output_paths list[str]  — Puede ser >1 en operaciones de split
parameters   dict  — DPI, modo, posición, etc.
error_message str | null
duration_ms  int
created_at / updated_at datetime
```

### PDFBookmark

```
id          UUID
job_id      UUID (FK Job)
title       str
target_page int  — Página destino (1-based)
level       int  — Profundidad (1 = raíz, máx. 5)
created_at  datetime
```

---

## 7. Referencia de endpoints

> **Base URL en desarrollo:** `http://localhost:8000/v1`  
> Todos los endpoints devuelven JSON. Los errores siguen el formato `{"detail": "..."}`.

---

### 7.1 Health

#### `GET /v1/health`

Comprueba que el servidor está activo.

**Respuesta 200**
```json
{
  "status": "ok",
  "timestamp": "2026-04-19T09:00:00Z",
  "version": "0.1.0",
  "trace_id": "abc-123"
}
```

---

### 7.2 Input Sources

#### `GET /v1/input-sources`

Lista todas las fuentes de entrada.

| Query param | Tipo | Por defecto | Descripción |
|-------------|------|-------------|-------------|
| `skip` | int | 0 | Offset de paginación |
| `limit` | int | 100 | Máximo de resultados (1–1000) |

**Respuesta 200** → `{ total: int, items: InputSourceResponse[] }`

---

#### `POST /v1/input-sources`

Crea una nueva fuente de entrada.

**Body**
```json
{
  "name": "FTP Proveedor",
  "type": "FTP",
  "priority": 80,
  "polling_interval_seconds": 300,
  "retry_count": 3,
  "config": {
    "host": "ftp.proveedor.com",
    "user": "pitstop",
    "password": "...",
    "path": "/salida"
  }
}
```

**Respuesta 201** → `InputSourceResponse`

---

#### `GET /v1/input-sources/{source_id}/polling-diagnostics`

Diagnóstico detallado de estado de polling para una fuente.

**Respuesta 200**
```json
{
  "source_id": "uuid",
  "source_name": "FTP Proveedor",
  "enabled": true,
  "next_poll_at": "2026-04-19T09:05:00Z",
  "last_polled_at": "2026-04-19T09:00:00Z",
  "last_success_at": "2026-04-19T09:00:00Z",
  "last_failure_at": null,
  "consecutive_failures": 0,
  "last_error_message": null,
  "observed_files_count": 12,
  "eligible_files_count": 3,
  "last_observed_at": "2026-04-19T09:00:00Z"
}
```

---

#### `GET /v1/input-sources/polling-diagnostics`

Lista diagnósticos de todas las fuentes. Soporta filtrado por alertas.

| Query param | Tipo | Por defecto | Descripción |
|-------------|------|-------------|-------------|
| `alerts_only` | bool | false | Solo fuentes con problemas activos |
| `min_consecutive_failures` | int | 1 | Umbral de fallos para considerar alerta |

---

#### `POST /v1/input-sources/poll`

Lanza el polling de todas las fuentes habilitadas inmediatamente (manual).

**Respuesta 202** → `{ total: int, items: PollingRunResponse[] }`

Cada `PollingRunResponse`:
```json
{
  "source_id": "uuid",
  "source_name": "FTP Proveedor",
  "discovered_jobs": 5,
  "created_jobs": 3,
  "skipped_duplicates": 2,
  "skipped_disabled": false
}
```

---

#### `POST /v1/input-sources/{source_id}/poll`

Lanza el polling de una fuente concreta.

**Respuesta 202** → `PollingRunResponse`

---

### 7.3 Jobs

#### `GET /v1/jobs`

Lista jobs con filtros opcionales.

| Query param | Tipo | Descripción |
|-------------|------|-------------|
| `status` | string | Filtrar por estado (`PENDING`, `PROCESSING`, etc.) |
| `source_id` | UUID | Filtrar por fuente de entrada |
| `skip` | int | Paginación |
| `limit` | int | Máximo de resultados |

**Respuesta 200** → `{ total: int, items: JobResponse[] }`

---

#### `GET /v1/jobs/{job_id}`

Obtiene el detalle de un job.

**Respuesta 200** → `JobResponse`  
**Respuesta 404** si no existe.

---

#### `POST /v1/jobs/{job_id}/status`

Actualiza el estado de un job (máquina de estados).

**Body**
```json
{
  "status": "COMPLETED",
  "destination_path": "/salida/archivo_procesado.pdf",
  "error_message": null,
  "metadata": {}
}
```

**Respuesta 200** → `JobResponse` actualizado  
**Respuesta 400** si la transición de estado no está permitida.

---

#### `GET /v1/jobs/{job_id}/history`

Historial de transiciones de estado para un job.

**Respuesta 200** → `{ total: int, items: JobHistoryResponse[] }`

---

### 7.4 Hot Folders

#### `GET /v1/hot-folders`

Lista todas las carpetas calientes.

**Respuesta 200** → `{ total: int, items: HotFolderResponse[] }`

---

#### `POST /v1/hot-folders`

Crea una carpeta caliente.

**Body**
```json
{
  "name": "Entrada A3",
  "input_path": "C:/pitstop/entrada",
  "output_path": "C:/pitstop/salida",
  "archive_path": "C:/pitstop/archivo",
  "enabled": true,
  "priority": 50,
  "process_subfolders": false,
  "max_concurrent_jobs": 4
}
```

**Respuesta 201** → `HotFolderResponse`

---

#### `GET /v1/hot-folders/{hot_folder_id}`

**Respuesta 200** → `HotFolderResponse`

---

#### `PUT /v1/hot-folders/{hot_folder_id}`

Actualiza una carpeta caliente. Todos los campos son opcionales.

**Respuesta 200** → `HotFolderResponse`

---

#### `DELETE /v1/hot-folders/{hot_folder_id}`

**Respuesta 204 No Content**

---

### 7.5 Archival

#### `GET /v1/archive/history`

Lista el historial de jobs archivados.

| Query param | Tipo | Descripción |
|-------------|------|-------------|
| `expired_only` | bool | Solo registros pasada la fecha de retención |
| `skip` / `limit` | int | Paginación |

**Respuesta 200** → `{ total: int, items: ArchivedJobHistoryResponse[] }`

---

#### `POST /v1/archive/{job_id}/rename`

Renombra el fichero archivado de un job.

**Body**
```json
{
  "new_name": "pedido_12345_v2.pdf",
  "destination_directory": "C:/pitstop/archivo/2026"
}
```

**Respuesta 200** → `ArchivedJobHistoryResponse` actualizado

---

### 7.6 Preflight Profiles y Action Lists

#### `GET /v1/preflight-profiles`

**Query:** `skip`, `limit`  
**Respuesta 200** → `{ total: int, items: PreflightProfileResponse[] }`

---

#### `POST /v1/preflight-profiles`

**Body**
```json
{
  "name": "Perfil CMYK Alta Calidad",
  "description": "Validación para impresión offset",
  "rules": {
    "min_resolution_dpi": 300,
    "max_pdf_version": "1.7",
    "require_embedded_fonts": true,
    "color_space": "CMYK"
  }
}
```

**Respuesta 201** → `PreflightProfileResponse`

---

#### `GET /v1/preflight-profiles/{profile_id}`

**Respuesta 200** → `PreflightProfileResponse`

---

#### `PUT /v1/preflight-profiles/{profile_id}`

Actualiza parcialmente un perfil. Los campos no incluidos no se modifican.  
Incrementa automáticamente el campo `version`.

**Respuesta 200** → `PreflightProfileResponse`

---

#### `DELETE /v1/preflight-profiles/{profile_id}`

**Respuesta 204 No Content**

---

#### `GET /v1/action-lists`

Lista las action lists disponibles.

**Respuesta 200** → `ActionListResponse[]`

---

#### `POST /v1/action-lists`

Crea una action list con sus acciones de corrección.

**Body**
```json
{
  "name": "Correcciones estándar",
  "actions": [
    { "type": "embed_fonts", "params": {} },
    { "type": "convert_rgb_to_cmyk", "params": { "profile": "ISOcoated" } }
  ]
}
```

**Respuesta 201** → `ActionListResponse`

---

### 7.7 Ejecución de Preflight

#### `POST /v1/jobs/{job_id}/preflight`

Ejecuta un perfil de preflight sobre el PDF del job.

**Body**
```json
{
  "profile_id": "uuid-del-perfil",
  "variable_set": { "cliente": "ACME", "tirada": "1000" }
}
```

**Respuesta 201** → `PreflightResultResponse`

```json
{
  "id": "uuid",
  "job_id": "uuid",
  "profile_id": "uuid",
  "status": "PASSED_WITH_WARNINGS",
  "duration_ms": 342,
  "metadata": {},
  "issues": [
    {
      "id": "uuid",
      "severity": "WARNING",
      "code": "LOW_RESOLUTION",
      "message": "Imagen en página 3 tiene resolución 200 dpi (mínimo 300)",
      "page_number": 3,
      "details": { "actual_dpi": 200, "required_dpi": 300 }
    }
  ],
  "created_at": "2026-04-19T09:00:00Z"
}
```

---

#### `GET /v1/jobs/{job_id}/preflight-results`

Lista todos los resultados de preflight de un job.

**Respuesta 200** → `{ total: int, items: PreflightResultResponse[] }`

---

#### `GET /v1/preflight-results/{result_id}`

**Respuesta 200** → `PreflightResultResponse`

---

### 7.8 Job Ticket

#### `POST /v1/jobs/{job_id}/job-ticket`

Sube y parsea un ticket JDF/XML asociado al job.

**Body**
```json
{
  "xml_content": "<?xml version=\"1.0\"?><JDF>...</JDF>"
}
```

**Respuesta 201** → `JobTicketResponse`
```json
{
  "id": "uuid",
  "job_id": "uuid",
  "variables": {
    "JobID": "12345",
    "ClientName": "ACME",
    "Quantity": "500"
  },
  "parsed_at": "2026-04-19T09:00:00Z"
}
```

---

### 7.9 Correcciones

#### `POST /v1/jobs/{job_id}/correct`

Aplica una action list al PDF del job.

**Body**
```json
{
  "action_list_id": "uuid-de-la-action-list",
  "dry_run": false,
  "output_dir": "C:/pitstop/salida/corregidos"
}
```

Con `dry_run: true` no escribe ningún fichero pero devuelve cuántos cambios se aplicarían.

**Respuesta 201** → `CorrectionResultResponse`
```json
{
  "id": "uuid",
  "job_id": "uuid",
  "action_list_id": "uuid",
  "status": "SUCCESS",
  "changes_applied": 3,
  "output_file_path": "C:/pitstop/salida/corregidos/archivo_corregido.pdf",
  "is_dry_run": false,
  "error_message": null,
  "duration_ms": 1250,
  "created_at": "2026-04-19T09:00:00Z"
}
```

---

#### `GET /v1/jobs/{job_id}/correction-results`

**Respuesta 200** → `{ total: int, items: CorrectionResultResponse[] }`

---

#### `GET /v1/correction-results/{result_id}`

**Respuesta 200** → `CorrectionResultResponse`

---

#### `GET /v1/action-types`

Catálogo de tipos de acciones de corrección soportadas por el motor.

**Respuesta 200**
```json
[
  {
    "type": "embed_fonts",
    "description": "Incrusta todas las fuentes no embebidas",
    "parameters_schema": {}
  },
  {
    "type": "convert_rgb_to_cmyk",
    "description": "Convierte imágenes RGB a CMYK",
    "parameters_schema": { "profile": { "type": "string" } }
  }
]
```

---

### 7.10 Reglas de Routing

#### `POST /v1/routing-rules`

Crea una regla de routing.

**Body**
```json
{
  "name": "Fallos a carpeta de revisión",
  "condition": {
    "field": "preflight_status",
    "operator": "==",
    "value": "FAILED"
  },
  "action": "MOVE_TO_PATH",
  "destination": "C:/pitstop/revision",
  "priority": 100,
  "enabled": true
}
```

**Respuesta 201** → `RoutingRuleResponse`

---

#### `GET /v1/routing-rules`

| Query param | Tipo | Descripción |
|-------------|------|-------------|
| `enabled_only` | bool | Solo reglas activas |
| `skip` / `limit` | int | Paginación |

**Respuesta 200** → `{ total: int, items: RoutingRuleResponse[] }`

---

#### `GET /v1/routing-rules/{rule_id}`

**Respuesta 200** → `RoutingRuleResponse`

---

#### `PUT /v1/routing-rules/{rule_id}`

Actualiza parcialmente una regla. Campos opcionales.

**Respuesta 200** → `RoutingRuleResponse`

---

#### `DELETE /v1/routing-rules/{rule_id}`

**Respuesta 204 No Content**

---

#### `POST /v1/jobs/{job_id}/route`

Evalúa las reglas de routing activas contra el contexto del job.

**Body**
```json
{
  "context": {
    "preflight_status": "FAILED",
    "source_type": "FTP",
    "filename": "pedido_123.pdf"
  }
}
```

**Respuesta 200**
```json
{
  "matched_rule": {
    "id": "uuid",
    "name": "Fallos a carpeta de revisión",
    "action": "MOVE_TO_PATH",
    "destination": "C:/pitstop/revision",
    ...
  },
  "message": "Regla 'Fallos a carpeta de revisión' coincide."
}
```

Si ninguna regla coincide, `matched_rule` es `null`.

---

### 7.11 Transformaciones PDF

Todos los endpoints de transformación devuelven **201 Created** y un `TransformationResultResponse`:

```json
{
  "id": "uuid",
  "job_id": "uuid",
  "operation": "SPLIT",
  "status": "SUCCESS",
  "output_paths": [
    "C:/pitstop/salida/split/archivo_p1.pdf",
    "C:/pitstop/salida/split/archivo_p2.pdf"
  ],
  "parameters": { "mode": "BY_PAGE" },
  "error_message": null,
  "duration_ms": 890,
  "created_at": "2026-04-19T09:00:00Z"
}
```

---

#### `POST /v1/jobs/{job_id}/flatten`

Rasteriza el PDF a páginas individuales (imágenes incrustadas en PDF).

**Body**
```json
{
  "output_dir": "C:/pitstop/salida/flattened",
  "dpi": 150
}
```

`dpi`: 72–600 (por defecto 150).

---

#### `POST /v1/jobs/{job_id}/split`

Divide el PDF según el modo indicado.

**Body**
```json
{
  "output_dir": "C:/pitstop/salida/split",
  "mode": "BY_PAGE_RANGE",
  "page_ranges": [[1, 3], [4, 6]]
}
```

| Modo | Descripción |
|------|-------------|
| `BY_PAGE` | Un PDF por página |
| `BY_PAGE_RANGE` | Un PDF por cada rango `[inicio, fin]` (1-based, inclusivo) |
| `BY_BOOKMARK` | Un PDF por cada marcador de nivel 1 |

`page_ranges` es obligatorio solo para `BY_PAGE_RANGE`.

---

#### `POST /v1/jobs/merge`

Concatena los PDFs de varios jobs en un único documento.

**Body**
```json
{
  "job_ids": ["uuid-1", "uuid-2", "uuid-3"],
  "output_dir": "C:/pitstop/salida/merged",
  "output_filename": "catalogo_completo.pdf"
}
```

Mínimo 2 job_ids. El orden del array determina el orden de concatenación.

---

#### `POST /v1/jobs/{job_id}/overlay`

Superpone el PDF de `overlay_job_id` sobre el PDF base (este job).

**Body**
```json
{
  "overlay_job_id": "uuid-del-overlay",
  "output_dir": "C:/pitstop/salida/overlay",
  "position": "TOP_RIGHT",
  "opacity": 0.5
}
```

`opacity`: 0.0–1.0 (por defecto 1.0).

---

#### `POST /v1/jobs/zip`

Empaqueta los PDFs de varios jobs en un archivo ZIP.

**Body**
```json
{
  "job_ids": ["uuid-1", "uuid-2"],
  "output_dir": "C:/pitstop/salida/zip",
  "archive_name": "lote_2026-04-19.zip"
}
```

---

#### `POST /v1/jobs/{job_id}/unzip`

Descomprime el ZIP del job en el directorio indicado.

**Body**
```json
{
  "output_dir": "C:/pitstop/salida/unzipped"
}
```

---

#### `GET /v1/jobs/{job_id}/transformation-results`

Lista el historial de transformaciones aplicadas a un job.

| Query param | Tipo | Por defecto |
|-------------|------|-------------|
| `skip` | int | 0 |
| `limit` | int | 100 |

**Respuesta 200** → `{ total: int, items: TransformationResultResponse[] }`

---

#### `GET /v1/transformation-results/{result_id}`

**Respuesta 200** → `TransformationResultResponse`

---

### 7.12 Bookmarks

#### `POST /v1/jobs/{job_id}/bookmarks/extract`

Extrae los marcadores del PDF y los persiste en base de datos.  
Si ya existían marcadores para este job, los reemplaza.

**Respuesta 200** → `{ total: int, items: PDFBookmarkResponse[] }`

```json
{
  "total": 6,
  "items": [
    { "id": "uuid", "job_id": "uuid", "title": "Portada", "target_page": 1, "level": 1, "created_at": "..." },
    { "id": "uuid", "job_id": "uuid", "title": "1. Introduccion", "target_page": 2, "level": 1, "created_at": "..." }
  ]
}
```

---

#### `GET /v1/jobs/{job_id}/bookmarks`

Lista los marcadores extraídos de un job.

| Query param | Tipo | Por defecto |
|-------------|------|-------------|
| `skip` | int | 0 |
| `limit` | int | 500 |

**Respuesta 200** → `{ total: int, items: PDFBookmarkResponse[] }`

---

### 7.13 Catálogo de operaciones

#### `GET /v1/pdf-operations`

Lista todas las operaciones de transformación soportadas con su esquema de parámetros.

**Respuesta 200** → `OperationCatalogResponse[]`

```json
[
  {
    "operation": "FLATTEN",
    "description": "Rasteriza el PDF a imágenes",
    "parameters_schema": { "dpi": { "type": "integer", "minimum": 72, "maximum": 600 } }
  }
]
```

---

## 8. Flujos de trabajo

### 8.1 Flujo de ingesta (polling)

```
Scheduler (tick cada N seg)
        │
        ▼
InputSourcePollingService.poll_all_enabled_sources()
        │
        ├── Para cada InputSource habilitada:
        │        │
        │        ▼
        │   FileSystemInputMonitor.scan(path)
        │        │
        │        ├── Descubre ficheros en el directorio
        │        ├── Registra cada fichero en InputFileObservation
        │        │   (con timestamp y hash/tamaño)
        │        └── Solo crea Job si el fichero ha sido observado
        │            en al menos 2 ciclos consecutivos (fichero estable)
        │
        ├── Para cada fichero estable nuevo:
        │        │
        │        ▼
        │   Crea Job con status=PENDING
        │   Envía webhook de notificación (si configurado)
        │
        └── Actualiza InputSourcePollingState
            (last_polled_at, next_poll_at, consecutive_failures)
```

El polling puede lanzarse también **manualmente** vía `POST /v1/input-sources/poll`.

---

### 8.2 Flujo preflight + corrección

```
1. Cliente sube ticket JDF (opcional)
   POST /v1/jobs/{id}/job-ticket
        │
        ▼
2. Ejecutar preflight
   POST /v1/jobs/{id}/preflight  { profile_id, variable_set? }
        │
        ▼
   PikepdfPreflightEngine.run(pdf_path, rules)
        │
        ├── Comprueba resolución de imágenes
        ├── Comprueba fuentes embebidas
        ├── Comprueba versión de PDF
        ├── Comprueba espacio de color
        └── Genera lista de ValidationIssue
        │
        ▼
   Persiste PreflightResult con status PASSED / PASSED_WITH_WARNINGS / FAILED
        │
3. (Si FAILED o PASSED_WITH_WARNINGS) Aplicar correcciones
   POST /v1/jobs/{id}/correct  { action_list_id, dry_run }
        │
        ▼
   PikepdfCorrectionEngine.apply(pdf_path, actions)
        │
        ├── Incrusta fuentes
        ├── Convierte espacios de color
        ├── Aplica otras acciones de la lista
        └── Escribe PDF corregido en output_dir
        │
        ▼
   Persiste CorrectionResult
        │
4. Evaluar routing
   POST /v1/jobs/{id}/route  { context }
        │
        ▼
   RoutingService.evaluate(context)
        │
        └── Devuelve la primera RoutingRule que coincide (por prioridad)
```

---

### 8.3 Flujo de transformación PDF

Cada operación sigue el mismo patrón:

```
POST /v1/jobs/{id}/<operación>  { parámetros }
        │
        ▼
TransformationService.<operación>(job_id, params)
        │
        ├── Resuelve input_path del job desde base de datos
        ├── Valida que el fichero existe en disco
        ├── Delega en PikepdfTransformEngine.<operación>(path, params)
        │        │
        │        └── Usa pikepdf para manipular el PDF
        │            Escribe resultados en output_dir
        │
        └── Persiste TransformationResult
            (operation, status, output_paths, duration_ms)
        │
        ▼
Devuelve TransformationResultResponse (201)
```

**Casos especiales:**

- **Merge** y **Zip**: reciben `job_ids[]` en lugar de un único `job_id` en la URL.
- **Split BY_BOOKMARK**: requiere que los marcadores estén en el nivel raíz del outline del PDF (`level=1`). Primero extrae bookmarks con `POST /bookmarks/extract` para verificar la estructura.
- **Flatten**: genera un PDF de páginas rasterizadas (no vectoriales). El DPI controla la resolución de la imagen embebida.

---

### 8.4 Flujo de routing

```
Sistema externo o lógica interna evalúa el contexto de un job:

POST /v1/jobs/{id}/route
{
  "context": {
    "preflight_status": "FAILED",
    "source_type": "FTP",
    "filename": "pedido_123.pdf",
    "priority": 80
  }
}
        │
        ▼
RoutingService.evaluate(context)
        │
        ├── Carga reglas habilitadas ordenadas por prioridad DESC
        ├── Para cada regla evalúa condition (field, operator, value)
        └── Devuelve la primera regla coincidente
        │
        ▼
Respuesta:
{
  "matched_rule": { ... },
  "message": "Regla 'Fallos a revisión' coincide."
}

El cliente es responsable de ejecutar la acción indicada (mover fichero, reintentar, notificar, etc.)
```

---

## 9. Frontend — páginas y componentes

### Rutas

| Ruta | Página | Título |
|------|--------|--------|
| `/` | DashboardPage | Dashboard |
| `/jobs` | JobsPage | Jobs |
| `/jobs/:id` | JobDetailPage | Job · {id} |
| `/preflight` | PreflightPage | Perfiles Preflight |
| `/routing` | RoutingPage | Reglas de Routing |
| `/input-sources` | InputSourcesPage | Input Sources |
| `/hot-folders` | HotFoldersPage | Hot Folders |
| `/archive` | ArchivePage | Historial |
| `/transformations` | TransformationsPage | Transformaciones PDF |

### Dashboard (`/`)

- Indicador de salud de la API (versión, online/offline)
- Cards de resumen: Total Jobs, Pendientes, Completados, Fallidos
- Tabla de últimos 10 jobs fallidos con mensaje de error

### Jobs (`/jobs`)

- Tabla paginada (20 por página) con filtro por estado
- Columnas: Nombre fichero, Fuente, Estado (badge coloreado), Tamaño, Creado, Completado
- Click en fila navega al detalle del job

### Job Detail (`/jobs/:id`)

Tres pestañas:

1. **Info** — Metadatos completos del job (ID, ruta, fuente, estado, prioridad, tamaño, tiempos, error)
2. **Preflight** — Ejecutar preflight (selector de perfil + dialog), ver resultados con lista de issues (icono de severidad, código, mensaje, página)
3. **Corrections** — Aplicar correcciones (selector de action list + checkbox dry-run + dialog), ver historial de correcciones

### Preflight (`/preflight`)

- Pestaña **Perfiles**: tabla con crear/editar/eliminar perfiles, visualización de reglas en JSON
- Pestaña **Action Lists**: lista con crear nuevas action lists

### Routing (`/routing`)

- Tabla de reglas con: nombre, condición (JSON), acción (badge coloreado), destino, prioridad
- Toggle enable/disable por regla
- CRUD completo (crear, editar, eliminar)

### Input Sources (`/input-sources`)

- Lista de fuentes con estado de polling
- Crear nueva fuente (modal con tipo, configuración)
- Diagnósticos expandibles por fuente: próximo poll, último éxito/fallo, fallos consecutivos, ficheros observados
- Botones: "Pollcar todas" / "Pollcar esta fuente"

### Hot Folders (`/hot-folders`)

- CRUD completo de carpetas calientes
- Toggle habilitado/deshabilitado
- Campos: input\_path, output\_path, archive\_path, prioridad, subcarpetas, concurrencia máxima

### Archive (`/archive`)

- Tabla paginada del historial de jobs archivados
- Columnas: Nombre, Fuente, Estado, Destino, Archivado, Retención hasta
- Renombrar fichero archivado (dialog inline)
- Filtro por expirados

### Transformaciones (`/transformations`)

Pestañas de operaciones PDF:

| Pestaña | Controles principales |
|---------|-----------------------|
| **Flatten** | Selector de job, DPI (72–600) |
| **Split** | Selector de job, modo (BY\_PAGE / BY\_PAGE\_RANGE / BY\_BOOKMARK), rangos de texto `"1-3, 4-6"` |
| **Merge** | Lista de jobs con botón `+`, nombre del fichero de salida |
| **Overlay** | Job base, job overlay, posición (5 opciones), opacidad (slider 0–1) |
| **Zip** | Lista de jobs (checkbox), nombre del archivo ZIP |
| **Unzip** | Selector de job ZIP |
| **Bookmarks** | Extraer bookmarks de un job, tabla de marcadores (título, página, nivel) |

Panel de resultados en la parte inferior: historial de transformaciones aplicadas al job seleccionado.

### Hooks de API (TanStack Query)

| Fichero | Hooks exportados |
|---------|-----------------|
| `api/health.ts` | `useHealth` |
| `api/jobs.ts` | `useJobs`, `useJob`, `useUpdateJobStatus` |
| `api/input-sources.ts` | `useInputSources`, `useCreateInputSource`, `usePollingDiagnostics`, `usePollAll`, `usePollSource` |
| `api/hot-folders.ts` | `useHotFolders`, `useCreateHotFolder`, `useUpdateHotFolder`, `useDeleteHotFolder` |
| `api/archival.ts` | `useArchivedHistory`, `useRenameArchivedFile` |
| `api/preflight.ts` | `usePreflightProfiles`, `useCreatePreflightProfile`, `useUpdatePreflightProfile`, `useDeletePreflightProfile`, `useActionLists`, `useCreateActionList`, `useRunPreflight`, `usePreflightResults`, `useUploadJobTicket` |
| `api/routing.ts` | `useRoutingRules`, `useCreateRoutingRule`, `useUpdateRoutingRule`, `useDeleteRoutingRule`, `useEvaluateRouting`, `useCorrectionResults`, `useApplyCorrection` |
| `api/transformations.ts` | `useTransformationResults`, `useBookmarks`, `useFlatten`, `useSplit`, `useMerge`, `useOverlay`, `useZip`, `useUnzip`, `useExtractBookmarks` |

---

## 10. Servicios de aplicación

### JobOrchestratorService

Gestiona las transiciones de estado de los jobs y persiste el historial.

```python
transition_status(job_id, new_status, destination_path?, error_message?, metadata?) → Job
```

Lanza `JobStatusTransitionError` si la transición no está permitida por la máquina de estados.  
Envía notificación via webhook tras cada transición exitosa.

---

### InputSourcePollingService

```python
async poll_all_enabled_sources(limit?) → list[PollingRunResult]
async poll_source(source_id) → PollingRunResult
```

Detecta ficheros estables (2 ciclos observados sin cambio de tamaño) antes de crear un Job.

---

### PollingSchedulerService

```python
add_source(source_id, interval_seconds) → None
remove_source(source_id) → None
tick() → None
```

El tick lo ejecuta el bucle de vida de FastAPI (`lifespan`) configurado mediante `INPUT_POLLING_SCHEDULER_TICK_SECONDS`.

---

### PreflightProfileService

CRUD de perfiles y action lists. Sin lógica de validación PDF (eso es el motor).

---

### PreflightService

```python
async run_preflight(job_id, profile_id, variable_set?) → PreflightResult
async attach_job_ticket(job_id, ticket) → JobTicket
async get_result(result_id) → PreflightResult | None
async list_results_for_job(job_id, skip, limit) → list[PreflightResult]
```

---

### CorrectionService

```python
async apply_corrections(job_id, action_list_id, dry_run, output_dir) → CorrectionResult
async get_result(result_id) → CorrectionResult
async list_results_for_job(job_id, skip, limit) → list[CorrectionResult]
supported_action_types() → list[dict]
```

---

### RoutingService

```python
async create_rule(...) → RoutingRule
async list_rules(skip, limit, enabled_only) → list[RoutingRule]
async evaluate(context: dict) → RoutingRule | None
async update_rule(rule_id, ...) → RoutingRule
async delete_rule(rule_id) → None
```

---

### TransformationService

```python
async flatten(job_id, output_dir, dpi) → TransformationResult
async split(job_id, output_dir, mode, page_ranges?) → TransformationResult
async merge(job_ids, output_dir, output_filename) → TransformationResult
async overlay(base_job_id, overlay_job_id, output_dir, position, opacity) → TransformationResult
async zip_job_files(job_ids, output_dir, archive_name) → TransformationResult
async unzip(job_id, output_dir) → TransformationResult
async get_result(result_id) → TransformationResult
async list_results_for_job(job_id, skip, limit) → list[TransformationResult]
supported_operations() → list[dict]
```

---

### BookmarkService

```python
async extract_and_save(job_id) → list[PDFBookmark]
async list_bookmarks(job_id, skip, limit) → list[PDFBookmark]
async count_bookmarks(job_id) → int
```

---

## 11. Motor pikepdf (infraestructura)

`PikepdfTransformEngine` (`backend/src/pitstop/infrastructure/engines/pikepdf_transform.py`) implementa todas las operaciones de transformación sobre el fichero físico en disco.

### Detalles de implementación relevantes

**Split BY_BOOKMARK:**  
Usa `pdf.open_outline()` para acceder al árbol de bookmarks. Cada `OutlineItem.destination` es un `pikepdf.Object` (Array), no una lista Python. La página de destino se resuelve mediante:

```python
pages_index = {page.obj.objgen: i + 1 for i, page in enumerate(pdf.pages)}
target_page = pages_index.get(dest[0].objgen, 1)
```

Solo se generan cortes en marcadores de **nivel 1** (raíz del outline). Los marcadores hijos (`level > 1`) se ignoran para el split pero se conservan en los PDFs resultantes.

**Extract Bookmarks:**  
Usa `with pdf.open_outline() as outline:` y recorre recursivamente `outline.root` con profundidad máxima de 5 niveles. Persiste cada marcador con su `target_page` y `level`.

**Flatten:**  
Convierte cada página a imagen en memoria al DPI indicado y la re-incrusta en un nuevo PDF de una página. El resultado son N PDFs de una página cada uno.

**Merge:**  
Usa `pikepdf.Pdf.new()` y el método `pages.extend()` para concatenar en el orden de `job_ids`.

**Overlay:**  
Renderiza el PDF overlay a imagen en memoria, calcula la posición según `OverlayPosition` y la incrusta sobre cada página del PDF base con la opacidad indicada.

**Zip / Unzip:**  
Usa el módulo estándar `zipfile` de Python para empaquetar/desempaquetar los ficheros de los jobs.

---

*Documento generado automáticamente a partir del código fuente de Pitstop.*
