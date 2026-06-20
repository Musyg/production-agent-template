"""Per-dependency circuit breaker: CLOSED -> OPEN -> HALF_OPEN -> CLOSED."""

from __future__ import annotations

import logging
import time
from enum import Enum

logger = logging.getLogger(__name__)


class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """Circuit breaker guarding a single dependency."""

    def __init__(
        self,
        name: str,
        failure_threshold: int = 5,
        recovery_timeout_s: float = 30.0,
        half_open_max_calls: int = 1,
    ) -> None:
        self.name = name
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout_s
        self.half_open_max = half_open_max_calls

        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.success_count = 0
        self.last_failure_time = 0.0
        self.half_open_calls = 0
        self.total_trips = 0

    def allow_request(self) -> bool:
        if self.state == CircuitState.CLOSED:
            return True
        if self.state == CircuitState.OPEN:
            if time.monotonic() - self.last_failure_time >= self.recovery_timeout:
                self.state = CircuitState.HALF_OPEN
                self.half_open_calls = 0
                logger.info("[cb:%s] OPEN -> HALF_OPEN (recovery elapsed)", self.name)
                return True
            return False
        if self.half_open_calls < self.half_open_max:
            self.half_open_calls += 1
            return True
        return False

    def record_success(self) -> None:
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.CLOSED
            self.half_open_calls = 0
            logger.info("[cb:%s] HALF_OPEN -> CLOSED", self.name)
        self.success_count += 1
        self.failure_count = 0

    def record_failure(self) -> None:
        self.failure_count += 1
        self.last_failure_time = time.monotonic()
        if self.state == CircuitState.HALF_OPEN:
            self.state = CircuitState.OPEN
            self.total_trips += 1
            logger.warning("[cb:%s] HALF_OPEN -> OPEN (probe failed)", self.name)
        elif self.state == CircuitState.CLOSED and self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self.total_trips += 1
            logger.warning("[cb:%s] CLOSED -> OPEN (%d failures)", self.name, self.failure_count)

    def status(self) -> dict:
        return {
            "name": self.name,
            "state": self.state.value,
            "failure_count": self.failure_count,
            "total_trips": self.total_trips,
        }


class CircuitBreakerRegistry:
    """Lazily-created circuit breakers keyed by dependency name."""

    def __init__(self, failure_threshold: int = 5, recovery_timeout_s: float = 30.0) -> None:
        self._breakers: dict[str, CircuitBreaker] = {}
        self._threshold = failure_threshold
        self._timeout = recovery_timeout_s

    def get(self, name: str) -> CircuitBreaker:
        cb = self._breakers.get(name)
        if cb is None:
            cb = CircuitBreaker(name, self._threshold, self._timeout)
            self._breakers[name] = cb
        return cb

    def summary(self) -> dict:
        return {name: cb.status() for name, cb in self._breakers.items()}

    def any_open(self) -> bool:
        return any(cb.state == CircuitState.OPEN for cb in self._breakers.values())
