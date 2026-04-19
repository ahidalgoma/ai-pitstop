# 17 - Estado actual y arranque de la siguiente sesion

## Decisiones cerradas
- `PITSTOP_API_BASE_URL` define la URL base de Pitstop por entorno.
- `PITSTOP_MODE` permite alternar entre `mock` y `http`.
- `DATABASE_URL` y `DB_SCHEMA` definen el acceso a PostgreSQL.
- Toda persistencia del proyecto vive en PostgreSQL y evoluciona con Alembic.
- Los roles base de `P0` son `viewer`, `operator`, `supervisor` y `admin`.
- `L2` requiere aprobacion de `supervisor` o superior.
- `L3` requiere aprobacion de `admin`.
- El MVP actual de `copilot-web` cubre chat, plan, aprobacion o rechazo, resultado, `trace_id`, `audit_id` e historial de turnos.
- Mientras Pitstop real no este disponible, el desarrollo avanza con adapters mock y fixtures JSON.

## Configuracion efectiva del backend

Archivo: `apps/ai-orchestrator/.env`

```env
PITSTOP_MODE=mock
PITSTOP_API_BASE_URL=http://localhost:8000/v1
PITSTOP_ACCESS_TOKEN=
PITSTOP_MOCK_DATA_DIR=fixtures/pitstop
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/pitstop_ai
DB_SCHEMA=public
ORCH_REQUEST_TIMEOUT_SECONDS=15
ORCH_DEFAULT_ROLE=operator
```

## Lo que ya quedo preparado
- persistencia base del orquestador en PostgreSQL;
- Alembic inicializado y migracion `0001_p0_base` aplicada;
- migracion `0002_stage2_approval_snapshot` aplicada para snapshot aprobado y rol de aprobacion;
- tools `P0` tipadas y registradas;
- adapter mock de Pitstop con fixtures locales;
- frontend conectado al backend real del orquestador;
- trazabilidad `trace_id` visible de punta a punta;
- validacion server-side de permisos efectivos para aprobacion y ejecucion `L2/L3`;
- snapshot persistido del payload aprobado antes de ejecutar;
- pruebas unitarias, de integracion y e2e del flujo principal.

## Verificacion actual
- backend con pruebas en verde;
- frontend compila correctamente con Vite;
- Alembic en `head`: `0002_stage2_approval_snapshot`;
- tablas base existentes: `audit_events`, `execution_plans`, `plan_approvals`, `session_memory`;
- flujo local disponible sin Pitstop real.

## Punto de arranque recomendado para la siguiente sesion
Abrir etapa 2 - ejecucion asistida.

Entregables recomendados:
- estados mas finos de aprobacion y ejecucion por tool;
- timeline paso a paso por tool;
- reflejar en frontend los nuevos estados operativos;
- integracion con Pitstop real o sandbox de test;
- primeras pruebas end-to-end con backend + frontend + entorno Pitstop real o simulado mas estricto.

## No bloquear el siguiente avance por Pitstop
La ausencia temporal de Pitstop real no impide seguir porque:
- el cliente HTTP ya soporta `mock` y `http`;
- los contratos `P0` y las tools prioritarias ya existen;
- la UI ya consume el orquestador y permite probar UX operativa localmente.

## Definicion practica del siguiente paso
La siguiente sesion puede empezar directamente por el segundo bloque de etapa 2: persistir y exponer estados intermedios de ejecucion por tool, reflejarlos en `copilot-web` y validar al menos un flujo asistido mas estricto contra sandbox o Pitstop real.
