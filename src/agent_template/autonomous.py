"""Optional autonomous loop: runs a job on a fixed interval."""

from __future__ import annotations

import asyncio
import logging
from collections.abc import Awaitable, Callable

logger = logging.getLogger(__name__)

Job = Callable[[], Awaitable[None]]


class AutonomousLoop:
    """Runs ``job`` every ``interval_s`` seconds until stopped."""

    def __init__(self, job: Job, interval_s: float = 60.0) -> None:
        self.job = job
        self.interval_s = interval_s
        self._task: asyncio.Task | None = None
        self.runs = 0

    async def _loop(self) -> None:
        while True:
            try:
                await self.job()
                self.runs += 1
            except Exception:
                logger.exception("[autonomous] job failed")
            await asyncio.sleep(self.interval_s)

    def start(self) -> None:
        if self._task is None:
            self._task = asyncio.create_task(self._loop())
            logger.info("[autonomous] started (interval=%ss)", self.interval_s)

    async def stop(self) -> None:
        if self._task is None:
            return
        self._task.cancel()
        try:
            await self._task
        except asyncio.CancelledError:
            pass
        self._task = None

    @property
    def running(self) -> bool:
        return self._task is not None
