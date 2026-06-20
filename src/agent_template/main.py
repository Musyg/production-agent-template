"""FastAPI application: lifespan wiring plus health, dashboard, and metrics."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI
from fastapi.responses import PlainTextResponse

from agent_template.autonomous import AutonomousLoop
from agent_template.circuit_breaker import CircuitBreakerRegistry
from agent_template.engine import Engine
from agent_template.health_monitor import HealthMonitor
from agent_template.metrics import Metrics
from agent_template.settings import Settings, get_settings


class AppState:
    """Holds the long-lived objects wired up at startup."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.metrics = Metrics()
        self.breakers = CircuitBreakerRegistry(
            failure_threshold=settings.cb_failure_threshold,
            recovery_timeout_s=settings.cb_recovery_timeout_s,
        )
        self.engine = Engine(name=settings.name)
        self.health = HealthMonitor(interval_s=settings.health_check_interval_s)
        self.autonomous: AutonomousLoop | None = None


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=settings.log_level)
    log = logging.getLogger(__name__)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        state: AppState = app.state.ctx
        await state.engine.initialize()
        state.health.start()
        if state.settings.autonomous_enabled:

            async def _job() -> None:
                await state.engine.process({"trigger": "autonomous"})
                state.metrics.inc("agent_autonomous_runs_total")

            state.autonomous = AutonomousLoop(_job, state.settings.autonomous_interval_s)
            state.autonomous.start()
        log.info("[app] %s ready", state.settings.name)
        yield
        if state.autonomous is not None:
            await state.autonomous.stop()
        await state.health.stop()
        await state.engine.cleanup()
        log.info("[app] %s stopped", state.settings.name)

    app = FastAPI(title=settings.name, version=settings.version, lifespan=lifespan)
    app.state.ctx = AppState(settings)

    @app.get("/health")
    async def health() -> dict[str, Any]:
        state: AppState = app.state.ctx
        healthy = state.health.all_healthy() and not state.breakers.any_open()
        return {
            "status": "ok" if healthy else "degraded",
            "agent": state.settings.name,
            "version": state.settings.version,
            "dependencies": state.health.summary(),
            "circuit_breakers": state.breakers.summary(),
        }

    @app.get("/dashboard")
    async def dashboard() -> dict[str, Any]:
        state: AppState = app.state.ctx
        return {
            "agent": state.settings.name,
            "version": state.settings.version,
            "autonomous": state.autonomous.running if state.autonomous else False,
            "metrics": state.metrics.snapshot(),
            "dependencies": state.health.summary(),
            "circuit_breakers": state.breakers.summary(),
        }

    @app.get("/metrics", response_class=PlainTextResponse)
    async def metrics() -> str:
        state: AppState = app.state.ctx
        return state.metrics.render_prometheus()

    @app.post("/process")
    async def process(payload: dict[str, Any]) -> dict[str, Any]:
        state: AppState = app.state.ctx
        state.metrics.inc("agent_process_requests_total")
        return await state.engine.process(payload)

    return app


app = create_app()
