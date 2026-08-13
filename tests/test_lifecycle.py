"""Tests for health monitoring and the optional autonomous loop."""

import asyncio

from agent_template.autonomous import AutonomousLoop
from agent_template.health_monitor import HealthMonitor


def test_health_monitor_invokes_recovery_callback():
    async def scenario() -> None:
        monitor = HealthMonitor()
        recovery_calls = 0

        async def unhealthy() -> bool:
            return False

        async def recover() -> bool:
            nonlocal recovery_calls
            recovery_calls += 1
            return True

        monitor.register("database", unhealthy, recover)
        await monitor.check_once()

        assert recovery_calls == 1
        assert monitor.all_healthy()
        assert monitor.summary()["database"]["consecutive_failures"] == 0

    asyncio.run(scenario())


def test_health_monitor_reports_unrecovered_dependency():
    async def scenario() -> None:
        monitor = HealthMonitor()

        async def unhealthy() -> bool:
            return False

        monitor.register("model-gateway", unhealthy)
        await monitor.check_once()

        assert not monitor.all_healthy()
        status = monitor.summary()["model-gateway"]
        assert status["healthy"] is False
        assert status["consecutive_failures"] == 1

    asyncio.run(scenario())


def test_autonomous_loop_runs_and_stops_cleanly():
    async def scenario() -> None:
        first_run = asyncio.Event()

        async def job() -> None:
            first_run.set()

        loop = AutonomousLoop(job, interval_s=0.01)
        loop.start()
        await asyncio.wait_for(first_run.wait(), timeout=1)
        await loop.stop()

        assert loop.runs >= 1
        assert not loop.running

    asyncio.run(scenario())
