# Pitstop AI Copilot — Kit de arranque v2

Este repositorio está preparado para que un equipo mixto de desarrollo y agentes de IA construya una **capa de copiloto/agente sobre la API de Pitstop** sin confusión de alcance, con **control estricto del contexto**, subagentes acotados y contratos claros entre componentes. La base funcional viene del proyecto Pitstop existente: jobs, preflight, correcciones, routing y transformaciones PDF.

## Qué trae esta v2

- documentación ordenada para lectura y ejecución,
- estructura de monorepo lista para crecer,
- esqueletos de código para `ai-orchestrator` y `copilot-web`,
- catálogo inicial de tools y contratos,
- motor de políticas con archivo YAML por defecto,
- estrategia explícita para **no saturar contexto**,
- estrategia de **subagentes por responsabilidad**,
- etapas, hitos, backlog y criterios de salida.

## Principios obligatorios

1. **Pitstop sigue siendo el motor determinista.**
2. **La IA opera solo a través de tools tipadas.**
3. **Ningún prompt es la fuente de verdad de políticas o permisos.**
4. **Toda ejecución sensible genera plan, aprobación y auditoría.**
5. **El contexto se inyecta por demanda y con presupuesto.**
6. **Los subagentes trabajan con contextos parciales, no globales.**

## Orden de lectura

1. `docs/00_contexto_base.md`
2. `docs/01_objetivo_y_alcance.md`
3. `docs/02_arquitectura_objetivo.md`
4. `docs/03_superficie_api_actual.md`
5. `docs/04_flujos_de_negocio_y_operacion.md`
6. `docs/05_modelo_de_tools_y_orquestacion.md`
7. `docs/06_guardrails_permisos_y_auditoria.md`
8. `docs/07_fases_etapas_y_hitos.md`
9. `docs/08_backlog_priorizado.md`
10. `docs/09_criterios_de_aceptacion.md`
11. `docs/10_riesgos_decisiones_y_supuestos.md`
12. `docs/11_operacion_handoff_y_runbook.md`
13. `docs/12_estructura_repositorio_y_convenciones.md`
14. `docs/13_contexto_presupuesto_y_compresion.md`
15. `docs/14_subagentes_y_protocolo_de_orquestacion.md`
16. `docs/15_blueprint_implementacion_v2.md`
17. `docs/16_backlog_de_implementacion_v2.md`
18. `docs/17_estado_actual_y_arranque.md`
19. `docs/skills.md`
20. `docs/agent.md`

## Arranque local rapido

1. Crear o actualizar el entorno: `conda env create -f environment.yml` o `conda env update -f environment.yml --prune`
2. Activar el entorno: `conda activate pitstop-ai-copilot`
3. Instalar el backend: `cd apps/ai-orchestrator && python -m pip install -e .[dev]`
4. Crear configuracion local: copiar `apps/ai-orchestrator/.env.example` a `.env`
5. Instalar el frontend: `cd apps/copilot-web && npm install`
6. Lanzar backend: `uvicorn pitstop_ai_orchestrator.main:app --reload --app-dir src`
7. Lanzar frontend: `npm run dev`

## Que sigue pendiente para pasar de kit a producto

- acceso real a la API de Pitstop en entorno de test o superior,
- wiring end-to-end de autenticacion JWT validada en backend,
- estados intermedios y timeline de ejecucion mas rica por tool,
- validacion operativa contra Pitstop real o sandbox estricto,
- pruebas end-to-end contra Pitstop real.
