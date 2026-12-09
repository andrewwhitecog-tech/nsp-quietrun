# nsp-quietrun (v1.1.0 — MIT)

**Stop background scripts, scheduled tasks, and automation runners from flashing black CMD windows across your Windows desktop.**

- **Zero Console Flashing:** Automatically applies Win32 `CREATE_NO_WINDOW` (`0x08000000`) on Windows.
- **CPU Priority Governance:** Runs batch/automation tasks at `BelowNormal` (`0x00004000`), `Idle` (`0x00000040`), or `Normal` (`0x00000020`).
- **UTF-8 Stream Enforcement:** Sets `PYTHONUTF8=1` and `PYTHONIOENCODING=utf-8` to prevent Windows CP1252 crashes.
- **Smart Virtualenv Discovery:** Automatically resolves `.venv\Scripts\python.exe` (or `.venv/bin/python` on POSIX) when invoking `--python-script`.
- **Graceful Failure & Timeout Receipts:** Missing executables exit cleanly with code `127` and timeouts exit cleanly with code `124` (no raw traceback), still writing `--receipt` JSON when requested.
- **Zero Dependencies:** 100% Python 3.10+ standard library.

## Important Behavior Notes
- **Buffered Output:** `stdout` and `stderr` are captured and written to your terminal after the child command completes (or times out). Use direct console execution for long-running interactive streams.
- **Plain-JSON Receipts:** When `--receipt <path>` is passed, the JSON file stores the full `command` list, `cwd`, `returncode`, `duration_sec`, `timed_out`, `error`, `stdout`, and `stderr` in plain text. Avoid passing secrets in CLI arguments or stdout when saving receipts.

## Quick Start
```bash
python -m nsp_quietrun.cli --priority below-normal -- python -c "print('Zero flash!')"
python -m nsp_quietrun.cli --python-script ./my_job.py --timeout 60 --receipt run_receipt.json
```

*Built by [NorthStar Prime](https://northstarprime.net/software/) · MIT License · AI-assisted engineering; automated test suite verified on Windows.*
