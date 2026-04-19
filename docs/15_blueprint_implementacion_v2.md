# 15 · Blueprint de implementacion v2

## Stack recomendado

### Backend
- Python 3.12
- FastAPI
- Pydantic v2
- httpx
- SQLAlchemy 2.x async
- Alembic
- asyncpg
- structlog
- pytest

### Frontend
- React
- TypeScript
- Vite
- TanStack Query
- zod

### Operacion
- Docker Compose para local
- PostgreSQL para auditoria, planes, memoria de sesion y aprobaciones
- Redis opcional para colas o eventos posteriores

## Decisiones clave

1. `ai-orchestrator` es un servicio independiente.
2. `copilot-web` consume al orquestador, no a Pitstop directamente para flujos IA.
3. Las tools viven como contratos y wrappers separados.
4. El policy engine se configura por archivos y no por prompts.
5. La memoria de sesion es corta y resumida, pero su persistencia vive en PostgreSQL.
6. La URL base de Pitstop se inyecta por entorno mediante `PITSTOP_API_BASE_URL`.
7. Toda persistencia se implementa en PostgreSQL y evoluciona con migraciones Alembic.
8. `copilot-web` en el MVP cubre chat, plan, aprobacion o rechazo, resultado y trazabilidad basica.
9. Mientras Pitstop no este disponible, el desarrollo se apoya en adapters mock y fixtures JSON compatibles con los contratos reales.
10. Cualquier excepcion a PostgreSQL como almacenamiento debe aprobarse explicitamente por el usuario.
