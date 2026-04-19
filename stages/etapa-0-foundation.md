# Etapa 0 - Foundation

## Objetivo
Dejar cerrada la base contract-first del proyecto para que la siguiente sesion tecnica pueda empezar a implementar `P0` sin reabrir decisiones de alcance, arquitectura ni operacion.

## Alcance de esta etapa
- validar la arquitectura objetivo y sus fronteras con Pitstop;
- cerrar la definicion inicial de agentes y skills;
- fijar los contratos base de tools `P0`;
- dejar una politica por defecto utilizable desde archivo;
- preparar los esqueletos minimos de apps y packages;
- aceptar la estrategia de contexto, compresion y subagentes.

## Evidencia en el repo
- arquitectura objetivo: `docs/02_arquitectura_objetivo.md`
- fases y backlog: `docs/07_fases_etapas_y_hitos.md`, `docs/16_backlog_de_implementacion_v2.md`
- estado actual y siguiente arranque: `docs/17_estado_actual_y_arranque.md`
- agentes: `docs/agent.md`
- skills: `docs/skills.md`
- contexto y compresion: `docs/13_contexto_presupuesto_y_compresion.md`
- subagentes y protocolo: `docs/14_subagentes_y_protocolo_de_orquestacion.md`
- policy baseline: `packages/policy-engine/policies.default.yaml`
- contratos base: `packages/tool-contracts/`
- esqueletos de app: `apps/ai-orchestrator/`, `apps/copilot-web/`
- packages base: `packages/policy-engine/`, `packages/tool-contracts/`, `packages/audit/`

## Checklist de cierre
- [x] Arquitectura objetivo documentada y alineada con el modelo contract-first.
- [x] Roles base `viewer`, `operator`, `supervisor` y `admin` definidos para `P0`.
- [x] `agent.md` y `skills.md` preparados como catalogo inicial de trabajo.
- [x] Contratos iniciales de tools presentes con esquema y ejemplos.
- [x] `policies.default.yaml` creado como baseline de permisos y confirmaciones.
- [x] Esqueletos iniciales de backend, frontend y packages disponibles en el monorepo.
- [x] Estrategia de contexto y subagentes documentada.
- [ ] Revisar consistencia final entre backlog `P0`, contratos y codigo scaffold.
- [ ] Declarar formalmente cerrada la etapa 0 y abrir la primera implementacion tecnica.

## Criterio practico de salida
La etapa 0 puede darse por cerrada cuando:
- no quedan decisiones abiertas sobre arquitectura base, politicas, contratos o estrategia de contexto;
- los artefactos del repo permiten empezar a construir `P0` sin bloquearse por definiciones faltantes;
- el siguiente objetivo tecnico queda explicitado y acotado.

## Siguiente paso recomendado
Abrir `P0` con foco en persistencia del orquestador:
- SQLAlchemy async + `asyncpg`;
- Alembic y primera migracion;
- tablas base: `audit_events`, `execution_plans`, `plan_approvals`, `session_memory`;
- wiring inicial de configuracion y session handling en `apps/ai-orchestrator`.

## Estado actual
Etapa 0 lista para cierre funcional. Lo razonable desde aqui es usar esta etapa como baseline documental y movernos a la primera implementacion tecnica de `P0`.
