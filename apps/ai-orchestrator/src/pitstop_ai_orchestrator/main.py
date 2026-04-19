from fastapi import FastAPI
from pitstop_ai_orchestrator.api.routes.health import router as health_router
from pitstop_ai_orchestrator.api.routes.copilot import router as copilot_router

app = FastAPI(title="Pitstop AI Orchestrator", version="0.1.0")
app.include_router(health_router, prefix="/v1")
app.include_router(copilot_router, prefix="/v1")

@app.get("/")
def root() -> dict[str, str]:
    return {"service": "pitstop-ai-orchestrator", "status": "ok"}
