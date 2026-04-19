# 03 · Superficie API actual

La API operativa confirmada de Pitstop vive bajo el prefijo `/v1`.

## Transporte y convenciones
- Autenticacion prevista: `Authorization: Bearer <jwt>` con Keycloak OIDC.
- Estado actual: backend sin validacion de token activa; frontend con wiring parcial de Keycloak.
- Trazabilidad: `X-Trace-ID` aceptado en request, generado si falta y propagado en response.
- CORS actual de desarrollo limitado a `localhost:5173` y `127.0.0.1:5173`.
- La base URL de Pitstop debe leerse desde `PITSTOP_API_BASE_URL` en `.env`; `localhost` es solo un valor de desarrollo.

## Dominios funcionales relevantes
- health,
- input sources y polling,
- jobs e historial,
- hot folders,
- preflight profiles,
- preflight results,
- action lists y correcciones,
- routing rules,
- transformaciones PDF,
- bookmarks,
- archive.

## Endpoints base ya confirmados
- `GET /v1/health`
- `GET /v1/jobs`
- `GET /v1/jobs/{job_id}`
- `GET /v1/jobs/{job_id}/history`
- `POST /v1/jobs/{job_id}/preflight`
- `GET /v1/action-lists`
- `POST /v1/jobs/{job_id}/correct`
- `GET /v1/jobs/{job_id}/correction-results`
- `GET /v1/routing-rules`
- `POST /v1/jobs/{job_id}/route`
- `POST /v1/jobs/{job_id}/flatten`
- `POST /v1/jobs/{job_id}/split`
- `POST /v1/jobs/merge`
- `POST /v1/jobs/{job_id}/overlay`
- `POST /v1/jobs/zip`
- `POST /v1/jobs/{job_id}/unzip`
- `GET /v1/input-sources`
- `POST /v1/input-sources/poll`
- `GET /v1/hot-folders`
- `GET /v1/archive/history`

## Implicacion para el copiloto
Esta superficie ya es suficiente para una capa de tools tipadas sin inventar payloads base. La referencia detallada de auth, payloads y UX queda consolidada en `docs/reference/pitstop_auth_api_ux_referencia.md`.
