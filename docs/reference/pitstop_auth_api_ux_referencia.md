# Pitstop - Referencia de autenticacion, API y UX

Fecha de consolidacion en este repo: 2026-04-19

Fuente externa incorporada:
- `C:\Users\angel\Downloads\AUTH-AND-API-REFERENCE.md`

## 1. Autenticacion

### Estado actual verificado
- Backend FastAPI sin guards activos.
- Frontend React con Keycloak preparado pero todavia no inicializado en `main.tsx`.
- El sistema actual debe considerarse en estado pre-autenticacion funcional.

### Mecanismo previsto
- Protocolo: OpenID Connect sobre OAuth 2.0.
- Flujo: Authorization Code + PKCE.
- Token: JWT Bearer.
- Refresh: gestionado por `keycloak-js`.
- El frontend adjunta `Authorization: Bearer <access_token>` cuando hay token disponible.

### Convenciones tecnicas relevantes
- El token previsto se expone en `window.__keycloak_token__`.
- No se almacenan credenciales de usuario en `localStorage` ni `sessionStorage`.
- El backend futuro debera validar la firma JWT contra el JWKS de Keycloak.

## 2. Cabeceras y trazabilidad

Cabeceras esperadas por defecto:

```http
Authorization: Bearer <access_token_jwt>
Content-Type: application/json
X-Trace-ID: <uuid-v4>
```

Reglas observadas:
- `X-Trace-ID` se acepta desde el cliente si viene informado.
- Si no llega, el backend actual genera uno.
- El mismo `X-Trace-ID` se devuelve en la respuesta.

## 3. CORS y errores

- CORS actual permitido solo para `http://localhost:5173` y `http://127.0.0.1:5173`.
- El frontend normaliza errores Axios leyendo `detail`, `message` o `error.message`.
- No existe todavia una politica de retry especifica para 401 o 403.
- Cuando el backend valide tokens, el error esperado para token invalido o expirado sera `401`.

## 4. Base URL y prefijo

- Base URL de desarrollo habitual: `http://localhost:8000/v1`
- Prefijo global: `/v1`
- En este proyecto, la URL de Pitstop no debe considerarse fija: debe configurarse por entorno mediante `PITSTOP_API_BASE_URL`.

## 5. Familias de endpoints confirmadas

Dominios y endpoints confirmados por la referencia adjunta:

- `GET /v1/health`
- `GET|POST /v1/input-sources`
- `GET /v1/input-sources/polling-diagnostics`
- `POST /v1/input-sources/poll`
- `POST /v1/input-sources/{source_id}/poll`
- `GET /v1/jobs`
- `GET /v1/jobs/{job_id}`
- `POST /v1/jobs/{job_id}/status`
- `GET /v1/jobs/{job_id}/history`
- `GET|POST /v1/hot-folders`
- `PUT|DELETE /v1/hot-folders/{hot_folder_id}`
- `GET|POST /v1/preflight-profiles`
- `POST /v1/jobs/{job_id}/preflight`
- `GET /v1/action-lists`
- `POST /v1/jobs/{job_id}/correct`
- `GET /v1/jobs/{job_id}/correction-results`
- `GET /v1/action-types`
- `GET|POST /v1/routing-rules`
- `POST /v1/jobs/{job_id}/route`
- `POST /v1/jobs/{job_id}/flatten`
- `POST /v1/jobs/{job_id}/split`
- `POST /v1/jobs/merge`
- `POST /v1/jobs/{job_id}/overlay`
- `POST /v1/jobs/zip`
- `POST /v1/jobs/{job_id}/unzip`
- `GET /v1/archive/history`
- `POST /v1/archive/{job_id}/rename`

## 6. Payloads y respuestas utiles para el orquestador

Confirmaciones relevantes para el diseno del copiloto:
- `GET /v1/jobs` y `GET /v1/jobs/{job_id}` devuelven identificadores, `status`, prioridad, timestamps y errores.
- `POST /v1/jobs/{job_id}/preflight` devuelve resultado estructurado con `status`, `duration_ms` e `issues`.
- `POST /v1/jobs/{job_id}/correct` acepta `action_list_id`, `dry_run` y `output_dir`.
- `POST /v1/jobs/{job_id}/route` devuelve `matched_rule` y mensaje, lo que encaja con una tool explicativa o evaluadora.
- Las transformaciones PDF devuelven `operation`, `status`, `output_paths`, `parameters` y `duration_ms`.
- Los errores esperables se concentran en `400`, `404`, `409`, `422` y `500`.

## 7. Consecuencias para el diseno de tools

Implicaciones directas:
- Ya se puede modelar el cliente HTTP del orquestador con `Authorization` opcional y `X-Trace-ID` obligatorio por convencion interna.
- El catalogo de tools puede mapearse 1:1 a endpoints reales sin inventar payloads base.
- `corrections.apply` debe soportar `dry_run`.
- `jobs.route` necesita modelar la posibilidad de que no haya regla aplicable.
- La capa de auditoria debe persistir `trace_id`, actor, plan, decision y resultados por tool.

## 8. UX actual del frontend Pitstop

Patron confirmado en la referencia:
- SPA React con `BrowserRouter`.
- `QueryClientProvider` de TanStack Query.
- Axios como cliente HTTP.
- Layout tipo `AppShell` con sidebar fija y topbar.
- Paginas ya previstas para dashboard, jobs, preflight, routing, input sources, hot folders, archive y transformations.

Esto importa para `copilot-web` porque:
- permite integrar el copiloto como una pantalla o modulo coherente con la SPA existente,
- favorece timeline, panel de plan y estado de salud reutilizando el patron de shell,
- hace razonable mantener React + TypeScript + TanStack Query como stack objetivo.
