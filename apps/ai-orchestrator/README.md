# ai-orchestrator

Servicio backend que expone la capa de copiloto/agente sobre Pitstop.

## Responsabilidades
- recibir peticiones de copiloto,
- construir `ContextPacket`,
- generar `ExecutionPlan`,
- evaluar políticas,
- gestionar aprobaciones,
- ejecutar tools seguras,
- auditar todo el flujo.

## P0 de persistencia
- configuracion de base: `DATABASE_URL` y `DB_SCHEMA`
- migraciones: Alembic en `apps/ai-orchestrator/alembic/`
- tablas base: `audit_events`, `execution_plans`, `plan_approvals`, `session_memory`

## Modo Pitstop
- `PITSTOP_MODE=mock` usa fixtures JSON locales para desarrollo
- `PITSTOP_MODE=http` llama a la API real definida en `PITSTOP_API_BASE_URL`
- `PITSTOP_ACCESS_TOKEN` permite adjuntar `Authorization: Bearer <token>` cuando exista
- `PITSTOP_MOCK_DATA_DIR` define el directorio de fixtures del adapter mock

## Comandos utiles
- instalar dependencias: `python -m pip install -e .[dev]`
- aplicar migraciones: `alembic upgrade head`
- arrancar API: `uvicorn pitstop_ai_orchestrator.main:app --reload --app-dir src`
