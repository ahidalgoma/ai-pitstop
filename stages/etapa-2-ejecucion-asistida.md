# Etapa 2 - Ejecucion asistida

## Objetivo
Elevar el copiloto desde la propuesta operativa hacia una ejecucion asistida mas rigurosa, con permisos `L2/L3`, aprobacion mas estricta, timeline util y trazabilidad suficiente para operar con seguridad controlada.

## Alcance de esta etapa
- endurecer la autorizacion para ejecuciones sensibles segun rol efectivo;
- congelar y auditar los argumentos aprobados antes de ejecutar;
- exponer estados mas finos de plan, aprobacion, ejecucion y error;
- mostrar una timeline operativa paso a paso por tool;
- preparar la integracion con Pitstop real o con un sandbox mas estricto que el mock actual;
- ampliar las pruebas para cubrir ejecucion asistida completa y errores operativos relevantes.

## Evidencia ya disponible en el repo
- endpoints de chat y confirmacion: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/api/routes/copilot.py`
- servicio orquestador y ejecucion: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/services/orchestrator_service.py`, `apps/ai-orchestrator/src/pitstop_ai_orchestrator/services/tool_runner.py`
- persistencia base para planes, aprobaciones, auditoria y memoria: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/db/`
- politicas base y reglas `L0-L3`: `packages/policy-engine/policies.default.yaml`, `docs/06_guardrails_permisos_y_auditoria.md`
- cliente Pitstop con `mock` y `http`: `apps/ai-orchestrator/src/pitstop_ai_orchestrator/tools/pitstop_client.py`
- UX operativa actual del copiloto: `apps/copilot-web/src/features/copilot/CopilotPage.tsx`
- contratos y ejemplos de tools prioritarias: `packages/tool-contracts/`, `packages/tool-contracts/examples/`
- pruebas actuales del flujo principal: `tests/unit/`, `tests/integration/`, `tests/e2e/`

## Entregables concretos de etapa 2
- validacion server-side de permisos efectivos para `L2` y `L3`, separando solicitud, aprobacion y ejecucion;
- snapshot persistido de argumentos aprobados por plan para impedir cambios silenciosos entre aprobacion y run;
- modelo de estados mas fino para plan y ejecucion, incluyendo al menos `draft`, `pending_approval`, `approved`, `rejected`, `running`, `succeeded` y `failed`;
- timeline por tool con inicio, fin, estado, argumentos efectivos, resultado resumido y error cuando aplique;
- soporte de ejecucion real o sandbox mas estricto en `PitstopClient`, con manejo claro de `404`, `409` y `422`;
- UX en `copilot-web` para seguir la ejecucion paso a paso sin depender solo del JSON final;
- pruebas end-to-end de ejecucion asistida con aprobacion, rechazo, fallo operativo y propagacion de `trace_id`.

## Checklist de cierre
- [x] Existe una base funcional de plan, aprobacion, auditoria y resultado desde etapa 1.
- [x] `trace_id` ya se propaga entre frontend, backend y capa de tools.
- [x] El backend ya soporta `mock` y `http` para evolucionar hacia integracion real.
- [ ] El backend valida permisos efectivos por rol antes de ejecutar `L2` y `L3`.
- [ ] Los argumentos aprobados quedan congelados y persistidos como snapshot ejecutable.
- [ ] La ejecucion registra estados intermedios y errores sin colapsarlo todo a exito o fallo final.
- [ ] La UI muestra timeline operativa por tool con estados, riesgos y resultado resumido.
- [ ] Los errores de Pitstop `404`, `409` y `422` se exponen de forma explicita en backend y frontend.
- [ ] Existe al menos un flujo de ejecucion asistida probado contra Pitstop real o sandbox estricto.
- [ ] La suite automatizada cubre aprobacion, rechazo, ejecucion y fallo operativo en etapa 2.

## Criterio practico de salida
La etapa 2 puede darse por cerrada cuando:
- una operacion `L2` puede solicitarse, aprobarse y ejecutarse con control de permisos y auditoria completa;
- los argumentos ejecutados coinciden exactamente con los argumentos aprobados;
- el usuario puede seguir en la UI el progreso real de la ejecucion y entender donde fallo si algo sale mal;
- el equipo puede validar al menos un flujo asistido fuera del mock basico, sin perder trazabilidad ni control.

## Estado actual
Etapa 2 preparada pero todavia no implementada como bloque propio. La base tecnica ya existe gracias a la etapa 1, pero faltan el endurecimiento de permisos, el modelo de estados de ejecucion y la experiencia operativa paso a paso que justifican esta fase.

## Siguiente paso recomendado
Abrir la implementacion de etapa 2 por este orden:
- reforzar backend con autorizacion efectiva y snapshot de argumentos aprobados;
- persistir y exponer estados intermedios de ejecucion por tool;
- reflejar esa timeline en `copilot-web`;
- cerrar con una primera integracion real o sandbox estricta y pruebas end-to-end del flujo asistido.
