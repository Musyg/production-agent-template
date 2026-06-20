from agent_template.circuit_breaker import CircuitBreaker, CircuitBreakerRegistry, CircuitState


def test_opens_after_threshold():
    cb = CircuitBreaker("dep", failure_threshold=3, recovery_timeout_s=60)
    for _ in range(3):
        assert cb.allow_request()
        cb.record_failure()
    assert cb.state == CircuitState.OPEN
    assert not cb.allow_request()


def test_half_open_then_close_on_success():
    cb = CircuitBreaker("dep", failure_threshold=1, recovery_timeout_s=0.0)
    cb.record_failure()
    assert cb.state == CircuitState.OPEN
    assert cb.allow_request()
    assert cb.state == CircuitState.HALF_OPEN
    cb.record_success()
    assert cb.state == CircuitState.CLOSED


def test_registry_any_open():
    reg = CircuitBreakerRegistry(failure_threshold=1)
    cb = reg.get("x")
    assert not reg.any_open()
    cb.record_failure()
    assert reg.any_open()
    assert "x" in reg.summary()
