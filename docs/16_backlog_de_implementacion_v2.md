# 16 · Backlog de implementacion v2

## P0 · Base obligatoria
- crear `pitstop client` con autenticacion y timeouts
- crear capa de persistencia PostgreSQL con SQLAlchemy async
- inicializar Alembic y primera migracion base
- definir modelos de request y response del orquestador
- implementar `ToolSpec`, `ToolResult`, `ExecutionPlan`
- implementar registro de tools
- implementar policy engine con archivo YAML
- implementar `ContextPacket`
- implementar endpoint `POST /v1/copilot/chat`
- implementar endpoint `POST /v1/copilot/plans/{plan_id}/confirm`
- implementar auditoria minima
- persistir auditoria, planes, aprobaciones y memoria corta en PostgreSQL
- crear adapters mock de Pitstop y fixtures JSON para desarrollo inicial

## P1 · UX operativa MVP
- pagina de copiloto
- vista de plan
- estados de aprobacion
- resultados de ejecucion
- trazabilidad basica por `trace_id`

## P1 · UX operativa posterior
- timeline de ejecucion

## P1 · Contexto y subagentes
- context builder
- planner agent
- safety agent
- summarizer
- compresion de tool results
