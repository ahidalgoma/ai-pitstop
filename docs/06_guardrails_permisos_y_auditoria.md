# 06 · Guardrails, permisos y auditoria

## Guardrails minimos
- nunca ejecutar `L3` sin confirmacion explicita,
- preferir `dry_run` cuando exista,
- no inventar IDs,
- no usar prompts como fuente de verdad de permisos,
- no confiar en roles del frontend sin validacion JWT server-side cuando la autenticacion quede activa,
- propagar `X-Trace-ID` en todas las llamadas del orquestador a Pitstop,
- tratar el estado actual sin guards como entorno de desarrollo o confianza controlada.

## Politica de autenticacion y autorizacion
- El mecanismo objetivo es Keycloak OIDC con Bearer JWT.
- El frontend puede adjuntar `Authorization: Bearer <token>`, pero la autorizacion real solo existe cuando el backend valida firma, emisor, audiencia y expiracion.
- `401` debe representar token invalido o expirado.
- `403` debe representar falta de permisos para la operacion solicitada.

## Roles base para P0
- `viewer`: solo `L0`
- `operator`: `L0` y `L1`, puede solicitar ejecuciones `L2` y `L3` pero no aprobarlas
- `supervisor`: puede aprobar y ejecutar `L2`
- `admin`: puede aprobar y ejecutar `L3` y administrar politicas

## Reglas de aprobacion para P0
- `L0`: sin aprobacion adicional
- `L1`: sin aprobacion adicional
- `L2`: requiere plan y aprobacion de `supervisor` o superior
- `L3`: requiere plan y aprobacion de `admin`

## Reglas operativas de ejecucion
- Para `corrections.apply`, ejecutar primero `dry_run` salvo que el usuario solicite expresamente la ejecucion real y tenga permiso.
- Para operaciones `L2` y `L3`, congelar los argumentos aprobados en el plan antes de ejecutar.
- Si Pitstop devuelve `404`, `409` o `422`, el copiloto debe exponer el error sin reinterpretarlo como exito parcial.
- Si no llega `X-Trace-ID` desde cliente, el orquestador debe generar uno antes de llamar a Pitstop.

## Persistencia obligatoria
- Toda persistencia del proyecto debe vivir en PostgreSQL.
- El esquema debe gestionarse con migraciones Alembic.
- La configuracion base de conexion debe exponerse mediante `DATABASE_URL` y `DB_SCHEMA`.
- No se debe introducir persistencia en memoria, ficheros locales o motores alternativos sin autorizacion explicita del usuario.

## Auditoria minima
- prompt recibido,
- identidad del actor cuando exista autenticacion,
- `trace_id`,
- plan generado,
- aprobacion,
- tools ejecutadas,
- argumentos efectivos por tool,
- resultados,
- respuesta final.
