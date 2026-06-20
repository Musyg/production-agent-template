from agent_template.metrics import Metrics


def test_counter_and_gauge():
    m = Metrics()
    m.inc("requests_total")
    m.inc("requests_total", 2)
    m.set_gauge("queue_depth", 5)
    snap = m.snapshot()
    assert snap["counters"]["requests_total"] == 3
    assert snap["gauges"]["queue_depth"] == 5


def test_prometheus_render():
    m = Metrics()
    m.inc("hits_total")
    text = m.render_prometheus()
    assert "# TYPE hits_total counter" in text
    assert "hits_total 1.0" in text
