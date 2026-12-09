"""CLI entrypoint for nsp-quietrun."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from .runner import PRIORITY_FLAGS, resolve_venv_python, run_quiet


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="quietrun", description="Zero-window-flash Windows process & Python runner.")
    parser.add_argument("--priority", choices=sorted(PRIORITY_FLAGS), default="below-normal")
    parser.add_argument("--cwd", type=Path, default=None)
    parser.add_argument("--timeout", type=float, default=None)
    parser.add_argument("--receipt", type=Path, default=None)
    parser.add_argument("--python-script", type=Path, default=None, help="Auto-detect .venv Python and run this script.")
    parser.add_argument("cmd", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)

    cmd = list(args.cmd)
    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if args.python_script:
        script = args.python_script.resolve()
        py = resolve_venv_python(script.parent)
        cmd = [str(py), str(script), *cmd]
    if not cmd:
        parser.error("Provide a command or --python-script")

    res = run_quiet(cmd, cwd=args.cwd, priority=args.priority, timeout=args.timeout, receipt_path=args.receipt)
    if res.stdout:
        sys.stdout.write(res.stdout)
    if res.stderr:
        sys.stderr.write(res.stderr)
    return res.returncode


if __name__ == "__main__":
    raise SystemExit(main())
