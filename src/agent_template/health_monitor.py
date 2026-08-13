"""Health monitor with application-defined dependency recovery callbacks."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

# A check returns True when the dependency is healthy.
HealthCheck = Callable[[], Awaitable[bool]]
# A recovery tries to restore the dependency; returns True on success.
Recovery = Callable[[], Awaitable[bool]]


class Dependency:
    def __init__(self, name: str, check: HealthCheck, recover: Recovery | None = None) -> None:
        self.name = name
        self.check = check
        self.recover = recover
        self.healthy = True
        self.consecutive_failures = 0

    def status(self) -> dict:
        return {
            "name": self.name,
            "healthy": self.healthy,
            "consecutive_failures": self.consecutive_failures,
        }


class HealthMonitor:
    """Periodically checks dependencies and invokes their optional recovery callbacks."""

    def __init__(self, interval_s: float = 15.0) -> None:
        self.interval_s = interval_s
        self._deps: dict[str, Dependency] = {}
        self._task: asyncio.Task | None = None

    def register(self, name: str, check: HealthCheck, recover: Recovery | None = None) -> None:
        self._deps[name] = Dependency(name, check, recover)

    async def check_once(self) -> None:
        for dep in self._deps.values():
            try:
                ok = await dep.check()
            except Exception:
                logger.exception("[health] check failed for %s", dep.name)
                ok = False
            if ok:
                dep.healthy = True
                dep.consecutive_failures = 0
                continue
            dep.healthy = False
            dep.consecutive_failures += 1
            logger.warning("[health] %s unhealthy (%d)", dep.name, dep.consecutive_failures)
            if dep.recover is None:
                continue
            try:
                if await dep.recover():
                    dep.healthy = True
                    dep.consecutive_failures = 0
                    logger.info("[health] %s recovered", dep.name)
            except Exception:
                logger.exception("[health] recovery failed for %s", dep.name)

    async def _loop(self) -> None:
        while True:
            await self.check_once()
            await asyncio.sleep(self.interval_s)

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._loop())

    async def stop(self) -> None:
        if self._task is None:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass
        self._task = None

    def all_healthy(self) -> bool:
        return all(d.healthy for d in self._deps.values())

    def summary(self) -> dict:
        return {name: dep.status() for name, dep in self._deps.items()}
