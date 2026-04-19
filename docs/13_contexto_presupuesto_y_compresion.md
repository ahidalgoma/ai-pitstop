# 13 · Contexto, presupuesto y compresión

## Objetivo

Evitar que el sistema se degrade por exceso de contexto, mezclas de dominios o prompts gigantescos.

## Regla base

**Ningún agente recibe el repositorio completo, ni la conversación completa, ni todas las respuestas de tools sin resumir.**

El orquestador debe construir un **paquete de contexto mínimo viable** para cada tarea.

## Context packet

Cada ejecución o subtarea recibe un `ContextPacket` con:
- `task_id`
- `goal`
- `user_role`
- `entities` necesarias (`job_id`, `profile_id`, etc.)
- `facts` verificados
- `constraints`
- `allowed_tools`
- `budget_tokens`
- `expected_output`

## Estrategias obligatorias

1. **Retrieval just-in-time**: solo se recupera contexto cuando hace falta.
2. **Partitioning**: separar contexto del usuario, operativo, tools y políticas.
3. **Resumen normalizado**: pasar hechos, ids, estados y riesgos; no blobs crudos.
4. **Compresión por hitos**: consolidar después de cada fase.
5. **Límite de profundidad**: máximo una replanificación por ejecución.
