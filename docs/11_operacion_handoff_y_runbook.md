# 11 · Operacion, handoff y runbook

## Handoff entre equipos o agentes
- actualizar las docs afectadas cuando cambie una decision,
- registrar ADR si cambia una decision estructural,
- revisar `skills.md` y `agent.md` si cambia la topologia de agentes,
- no introducir persistencia fuera de PostgreSQL sin autorizacion explicita del usuario,
- no fijar en codigo la URL de Pitstop; debe salir de `PITSTOP_API_BASE_URL`.

## Estado ya confirmado
- objetivo: construir una capa de copiloto sobre la API de Pitstop, no reescribir Pitstop,
- arquitectura: `copilot-web -> ai-orchestrator -> tool layer -> API Pitstop`,
- autenticacion objetivo: Keycloak OIDC con Bearer JWT,
- base URL de Pitstop configurable por `.env` mediante `PITSTOP_API_BASE_URL`,
- persistencia obligatoria: PostgreSQL,
- migraciones obligatorias: Alembic,
- configuracion de base de datos: `DATABASE_URL` y `DB_SCHEMA`,
- roles base `P0`: `viewer`, `operator`, `supervisor`, `admin`,
- MVP web: chat, plan, aprobacion o rechazo, resultado y trazabilidad basica,
- estrategia inicial mientras Pitstop no este disponible: adapters mock + fixtures JSON.

## Runbook base
1. revisar etapa activa y backlog `P0`,
2. revisar decisiones cerradas en `docs/05`, `docs/06`, `docs/15` y `docs/16`,
3. validar configuracion local en `apps/ai-orchestrator/.env`,
4. implementar en vertical corta y verificable,
5. probar contra mocks compatibles con contratos reales,
6. documentar cambios y preparar siguiente handoff.

## Proxima sesion: punto de arranque recomendado
1. preparar base async de SQLAlchemy,
2. inicializar Alembic,
3. definir modelos persistentes minimos: auditoria, planes, aprobaciones y memoria corta,
4. crear capa repositorio o acceso a datos,
5. conectar el orquestador a persistencia real,
6. dejar mock de Pitstop listo para pruebas de integracion.

## Criterio de listo para arrancar
Se puede iniciar la implementacion aunque Pitstop no este disponible, siempre que:
- las contracts de tools sigan la referencia documentada,
- la persistencia vaya a PostgreSQL,
- las pruebas iniciales usen mocks o fixtures compatibles,
- la URL real de Pitstop siga siendo intercambiable por configuracion.
