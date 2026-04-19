# 05 · Modelo de tools y orquestacion

## Secuencia operativa
1. Recibir prompt.
2. Clasificar intencion.
3. Resolver contexto minimo.
4. Construir plan.
5. Evaluar politica.
6. Pedir confirmacion si aplica.
7. Ejecutar tools.
8. Renderizar respuesta.
9. Auditar.

## Niveles de riesgo
- L0: solo lectura
- L1: propuesta o simulacion sin efecto persistente
- L2: ejecucion confirmable con impacto operativo acotado
- L3: ejecucion sensible o cambio persistente de configuracion o estado

## Catalogo inicial de tools sobre endpoints reales
- `health.get` -> `GET /v1/health`
- `jobs.list` -> `GET /v1/jobs`
- `jobs.get` -> `GET /v1/jobs/{job_id}`
- `jobs.history.list` -> `GET /v1/jobs/{job_id}/history`
- `preflight.profiles.list` -> `GET /v1/preflight-profiles`
- `preflight.run` -> `POST /v1/jobs/{job_id}/preflight`
- `action_lists.list` -> `GET /v1/action-lists`
- `corrections.apply` -> `POST /v1/jobs/{job_id}/correct`
- `routing.rules.list` -> `GET /v1/routing-rules`
- `routing.evaluate` -> `POST /v1/jobs/{job_id}/route`
- `transformations.flatten` -> `POST /v1/jobs/{job_id}/flatten`
- `transformations.split` -> `POST /v1/jobs/{job_id}/split`
- `archive.history.list` -> `GET /v1/archive/history`

## Clasificacion inicial propuesta por tool
Esta clasificacion es suficiente para arrancar `P0`, aunque debe cerrarse despues con la matriz final de roles y aprobaciones.

- `health.get`, `jobs.list`, `jobs.get`, `jobs.history.list`, `preflight.profiles.list`, `action_lists.list`, `routing.rules.list`, `archive.history.list` -> `L0`
- `routing.evaluate` -> `L1`
- `preflight.run` -> `L2`
- `corrections.apply` con `dry_run=true` -> `L2`
- `corrections.apply` con `dry_run=false` -> `L3`
- `transformations.flatten`, `transformations.split` -> `L3`

## Reglas de modelado
- Cada tool debe mapearse a un endpoint concreto y versionado.
- Las tools de escritura deben declarar si aceptan `dry_run`.
- Los IDs deben venir de contexto previo o entrada explicita del usuario; nunca se inventan.
- El `trace_id` debe propagarse en cada llamada a tool.
- El resultado normalizado de cada tool debe incluir `status`, `payload`, `errors` y `trace_id`.
