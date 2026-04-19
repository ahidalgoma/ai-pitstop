PYTHON_APP=apps/ai-orchestrator
WEB_APP=apps/copilot-web

help:
	@echo "Targets: bootstrap, lint-docs, run-api, test"

bootstrap:
	@echo "1) Crear venv en $(PYTHON_APP)"
	@echo "2) Instalar dependencias Python con uv/pip"
	@echo "3) Instalar dependencias web con pnpm en $(WEB_APP)"
	@echo "4) Revisar docs/15_blueprint_implementacion_v2.md"

lint-docs:
	@test -f docs/13_contexto_presupuesto_y_compresion.md
	@test -f docs/14_subagentes_y_protocolo_de_orquestacion.md
	@test -f docs/15_blueprint_implementacion_v2.md
	@echo "Docs base OK"

run-api:
	@echo "uvicorn pitstop_ai_orchestrator.main:app --reload --app-dir $(PYTHON_APP)/src"

test:
	@echo "Definir pytest + vitest en etapas posteriores"
