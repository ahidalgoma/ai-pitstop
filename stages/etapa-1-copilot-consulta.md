# Etapa 1 - Copilot de consulta y propuesta

## Objetivo
Dejar operativo un copiloto capaz de responder consultas, proponer planes y mostrar trazabilidad sin depender de Pitstop real para el desarrollo diario.

## Alcance de esta etapa
- responder consultas `L0` con hechos y contexto minimo;
- generar planes antes de cualquier ejecucion sensible;
- exponer aprobacion o rechazo de planes desde la UI;
- mostrar resultados, `trace_id` y `audit_id` en la experiencia web;
- mantener el desarrollo desacoplado de Pitstop mediante mocks y fixtures.

## Evidencia en el repo
- endpoint de chat: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/api/routes/copilot.py`
- servicio orquestador: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/services/orchestrator_service.py`
- planner y tools `P0`: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/services/planner.py`, `apps/ai-orchestrator/src/pitstop_ai_orchestrator/tools/`
- persistencia y auditoria: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/db/`, `packages/audit/`
- adapter mock de Pitstop: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/tools/pitstop_client.py`
- fixtures mock: `apps/ai-orchestrator/fixtures/pitstop/`
- UI de copiloto conectada al backend: `apps/copilot-web/src/features/copilot/CopilotPage.tsx`
- cliente frontend del orquestador: `apps/copilot-web/src/features/copilot/api.ts`
- contratos de ejemplo `P0`: `packages/tool-contracts/examples/`
- pruebas backend: `tests/unit/`, `tests/integration/`, `tests/e2e/`

## Checklist de cierre
- [x] `POST /v1/copilot/chat` operativo con respuestas directas y planes.
- [x] `POST /v1/copilot/plans/{plan_id}/confirm` operativo con aprobacion y rechazo.
- [x] Planes visibles en frontend con steps, riesgo y confirmacion.
- [x] Resultado de ejecucion visible en frontend con `audit_id`.
- [x] `trace_id` propagado entre frontend, backend y tool layer.
- [x] Historial de turnos y timeline operativa en `copilot-web`.
- [x] Atajos UX para flujos prioritarios de etapa 1.
- [x] Adapter mock y fixtures de Pitstop listos para desarrollo local.
- [x] Suite automatizada cubriendo router, planner, cliente mock y flujo e2e basico.
- [ ] Validar el flujo contra Pitstop real o entorno de test cuando este disponible.

## Criterio practico de salida
La etapa 1 puede darse por cerrada cuando:
- el usuario puede consultar, recibir un plan y confirmar o rechazar desde la UI;
- la trazabilidad minima queda visible y persistida;
- el equipo puede desarrollar y probar sin bloquearse por la ausencia temporal de Pitstop real.

## Estado actual
Etapa 1 funcionalmente avanzada y lista para cierre practico. El MVP ya cubre chat, plan, confirmacion, resultado, `trace_id`, `audit_id`, historial de turnos y modo mock.

## Siguiente paso recomendado
Abrir la etapa 2 con foco en ejecucion asistida real:
- endurecer permisos y estados de aprobacion `L2`;
- mejorar timeline de ejecucion paso a paso;
- preparar integracion contra Pitstop real o sandbox;
- empezar a modelar handoff hacia flujos semiautonomos sin perder control de plan y auditoria.
