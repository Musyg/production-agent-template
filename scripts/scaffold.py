"""Scaffold a new agent instance from this template.

The template is configured entirely through environment variables (see
``agent_template.settings``). This script writes a ready-to-use ``.env`` for a
new instance and prints the command to run it. No machine-specific assumptions.
"""

from __future__ import annotations

import argparse
from pathlib import Path

ENV_TEMPLATE = """\
AGENT_NAME={name}
AGENT_PORT={port}
AGENT_LOG_LEVEL={log_level}
AGENT_AUTONOMOUS_ENABLED={autonomous}
AGENT_AUTONOMOUS_INTERVAL_S={interval}
"""


def build_env(name: str, port: int, log_level: str, autonomous: bool, interval: float) -> str:
    """Render the ``.env`` contents for a new agent instance."""
    return ENV_TEMPLATE.format(
        name=name,
        port=port,
        log_level=log_level,
        autonomous=str(autonomous).lower(),
        interval=interval,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Scaffold a new agent instance.")
    parser.add_argument("--name", required=True, help="Agent name, e.g. 'orders-agent'.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--log-level", default="INFO")
    parser.add_argument("--autonomous", action="store_true", help="Enable the autonomous loop.")
    parser.add_argument("--interval", type=float, default=60.0, help="Autonomous interval (s).")
    parser.add_argument("--out", default=".env", help="Output path (default: .env).")
    parser.add_argument("--dry-run", action="store_true", help="Print instead of writing.")
    args = parser.parse_args(argv)

    content = build_env(args.name, args.port, args.log_level, args.autonomous, args.interval)
    if args.dry_run:
        print(content, end="")
        return 0

    out = Path(args.out)
    out.write_text(content)
    print(f"Wrote {out}")
    print(f"Run it with: uvicorn agent_template.main:app --port {args.port}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
