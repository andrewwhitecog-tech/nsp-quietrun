"""Zero-window-flash Windows subprocess and Python runner (stdlib-only, MIT)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Mapping, Sequence

CREATE_NO_WINDOW = 0x08000000
PRIORITY_FLAGS = {
    "normal": 0x00000020,
    "below-normal": 0x00004000,
    "idle": 0x00000040,
}


@dataclass(frozen=True)
class RunReceipt:
    command: list[str]
    cwd: str
    returncode: int
    duration_sec: float
    priority: str
    creationflags: int
    stdout: str
    stderr: str
    timed_out: bool = False
    error: str = ""


def _decode_stream(data: str | bytes | None) -> str:
    if data is None:
        return ""
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="replace")
    return data


def resolve_venv_python(start_dir: Path) -> Path:
    """Walk upward from start_dir to locate a local .venv Python interpreter."""
    cur = start_dir.resolve()
    for parent in (cur, *cur.parents):
        win_py = parent / ".venv" / "Scripts" / "python.exe"
        if win_py.is_file():
            return win_py
        posix_py = parent / ".venv" / "bin" / "python"
        if posix_py.is_file():
            return posix_py
    return Path(sys.executable)


def build_env(extra: Mapping[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ)
    env["PYTHONUTF8"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if extra:
        env.update(extra)
    return env


def run_quiet(
    command: Sequence[str],
    *,
    cwd: Path | str | None = None,
    priority: str = "below-normal",
    timeout: float | None = None,
    extra_env: Mapping[str, str] | None = None,
    receipt_path: Path | str | None = None,
) -> RunReceipt:
    if not command:
        raise ValueError("command must not be empty")
    if priority not in PRIORITY_FLAGS:
        raise ValueError(f"Unsupported priority {priority!r}; choose from {sorted(PRIORITY_FLAGS)}")
    run_cwd = Path(cwd).resolve() if cwd else Path.cwd()
    flags = (CREATE_NO_WINDOW | PRIORITY_FLAGS[priority]) if os.name == "nt" else 0
    cmd_list = [str(c) for c in command]

    t0 = time.monotonic()
    timed_out = False
    error_msg = ""
    stdout_txt = ""
    stderr_txt = ""
    returncode = 0

    try:
        proc = subprocess.run(
            cmd_list,
            cwd=str(run_cwd),
            env=build_env(extra_env),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=flags,
        )
        returncode = proc.returncode
        stdout_txt = proc.stdout or ""
        stderr_txt = proc.stderr or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        returncode = 124
        stdout_txt = _decode_stream(exc.stdout)
        stderr_txt = _decode_stream(exc.stderr)
        error_msg = f"Command timed out after {timeout}s"
        if not stderr_txt:
            stderr_txt = error_msg + "\n"
    except FileNotFoundError as exc:
        returncode = 127
        error_msg = f"Executable not found: {cmd_list[0]} ({exc})"
        stderr_txt = error_msg + "\n"
    except PermissionError as exc:
        returncode = 126
        error_msg = f"Permission denied executing {cmd_list[0]} ({exc})"
        stderr_txt = error_msg + "\n"
    except OSError as exc:
        returncode = 126
        error_msg = f"OS error executing {cmd_list[0]}: {exc}"
        stderr_txt = error_msg + "\n"

    dt = round(time.monotonic() - t0, 4)
    receipt = RunReceipt(
        command=cmd_list,
        cwd=str(run_cwd),
        returncode=returncode,
        duration_sec=dt,
        priority=priority,
        creationflags=flags,
        stdout=stdout_txt,
        stderr=stderr_txt,
        timed_out=timed_out,
        error=error_msg,
    )
    if receipt_path is not None:
        rp = Path(receipt_path)
        rp.parent.mkdir(parents=True, exist_ok=True)
        rp.write_text(json.dumps(asdict(receipt), indent=2) + "\n", encoding="utf-8", newline="\n")
    return receipt
