from scripts.scaffold import build_env, main


def test_build_env_contains_fields():
    env = build_env("orders-agent", 8123, "INFO", True, 30.0)
    assert "AGENT_NAME=orders-agent" in env
    assert "AGENT_PORT=8123" in env
    assert "AGENT_AUTONOMOUS_ENABLED=true" in env


def test_main_dry_run(capsys):
    rc = main(["--name", "x", "--port", "9000", "--dry-run"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "AGENT_NAME=x" in out
    assert "AGENT_PORT=9000" in out
