"""Business logic engine. Customize this for your agent."""

from __future__ import annotations

import logging
import time
from typing import Any

logger = logging.getLogger(__name__)


class Engine:
    """Core business logic. Replace ``process`` with your own implementation."""

    def __init__(self, name: str = "agent-template") -> None:
        self.name = name
        self._ready = False

    async def initialize(self) -> None:
        """One-time async setup (load models, open connections, warm caches)."""
        logger.info("[engine] initializing")
        # >>> your init logic here <<<
        self._ready = True
        logger.info("[engine] ready")

    async def process(self, payload: dict[str, Any]) -> dict[str, Any]:
        """Handle one unit of work. Replace with your own logic."""
        if not self._ready:
            await self.initialize()
        start = time.perf_counter()
        # >>> your business logic here <<<
        result: dict[str, Any] = {
            "status": "processed",
            "agent": self.name,
            "input_keys": sorted(payload),
        }
        result["took_ms"] = round((time.perf_counter() - start) * 1000, 2)
        return result

    async def cleanup(self) -> None:
        """Release resources on shutdown."""
        logger.info("[engine] cleanup")
        self._ready = False
