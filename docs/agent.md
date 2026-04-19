# Definición de agentes

| Agente | Misión | Entradas principales | Salidas principales | Skills |
|---|---|---|---|---|
| Product & Scope Agent | Mantener alineados contexto, alcance, prioridades y entregables | objetivo del proyecto, feedback del negocio, backlog, riesgos | decisiones de alcance, priorización, aclaraciones de contexto | SK-01, SK-10 |
| Architecture Agent | Diseñar y custodiar la arquitectura objetivo y sus fronteras | contexto base, API actual, restricciones técnicas | decisiones de arquitectura, componentes, trade-offs | SK-02, SK-03, SK-05, SK-11 |
| Contract Agent | Definir contratos de tools, modelos, payloads y esquemas | casos de uso, endpoints, requisitos FE/BE | modelos tipados, esquemas, ejemplos de payload, validaciones | SK-03, SK-13 |
| Context Agent | Construir paquetes de contexto mínimos y resúmenes utilizables | tarea activa, hechos recuperados, entidades relevantes | context packets, compresión, resúmenes, límites de contexto | SK-11 |
| Planner Agent | Transformar intención y contexto en planes ejecutables | contexto acotado, catálogo de tools, reglas | execution plans, precondiciones, riesgos, rollback básico | SK-05, SK-12 |
| Safety & QA Agent | Validar seguridad, permisos, pruebas y criterios de aceptación | catálogo de tools, políticas, flujos, backlog | matriz de pruebas, incidencias, validación de release | SK-08, SK-09, SK-12 |
| Backend Orchestrator Agent | Implementar el servicio de orquestación y el runtime de tools | arquitectura, contratos, políticas, backlog técnico | endpoints del orquestador, planner, runner, errores normalizados | SK-06, SK-08, SK-13 |
| Frontend Copilot Agent | Integrar el copiloto en la interfaz de usuario | flujos UX, contratos del orquestador, roles | panel conversacional, vista de plan, confirmaciones, timeline | SK-04, SK-07, SK-13 |
| Delivery Agent | Coordinar etapas, handoffs, documentación viva y salida de hitos | backlog, criterios de salida, ADRs, riesgos | checklists de etapa, handoffs, seguimiento de avance | SK-10 |
