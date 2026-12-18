"""Launch both the FastAPI backend and Streamlit UI for LexiDraft AI."""

import argparse
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent


def _resolve_python() -> str:
    """Prefer the project's .venv Python if present, otherwise use sys.executable."""
    candidates = [
        ROOT_DIR / ".venv" / "Scripts" / "python.exe",
        ROOT_DIR / ".venv" / "bin" / "python",
    ]
    for candidate in candidates:
        if candidate.exists():
            return str(candidate)
    return sys.executable


def _terminate_process(proc: subprocess.Popen, name: str) -> None:
    if proc.poll() is not None:
        return
    print(f"Stopping {name}...")
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
        proc.wait(timeout=5)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run LexiDraft AI backend and Streamlit UI.")
    parser.add_argument("--host", default="127.0.0.1", help="Backend host (default: 127.0.0.1)")
    parser.add_argument("--backend-port", type=int, default=8000, help="Backend port (default: 8000)")
    parser.add_argument("--ui-port", type=int, default=8501, help="Streamlit UI port (default: 8501)")
    parser.add_argument("--reload", action="store_true", help="Enable Uvicorn auto-reload")
    args = parser.parse_args()

    python_exe = _resolve_python()
    env = os.environ.copy()
    env.setdefault("LEXIDRAFT_API_BASE", f"http://{args.host}:{args.backend_port}")

    backend_cmd = [
        python_exe,
        "-m",
        "uvicorn",
        "main:app",
        "--host",
        args.host,
        "--port",
        str(args.backend_port),
    ]
    if args.reload:
        backend_cmd.append("--reload")

    ui_cmd = [
        python_exe,
        "-m",
        "streamlit",
        "run",
        str(ROOT_DIR / "ui" / "app.py"),
        "--server.port",
        str(args.ui_port),
    ]

    print(f"Using Python: {python_exe}")
    print(f"Starting FastAPI backend at http://{args.host}:{args.backend_port}")
    print(f"Starting Streamlit UI at http://localhost:{args.ui_port}")
    print("Press Ctrl+C to stop both servers.\n")

    backend_proc = subprocess.Popen(backend_cmd, cwd=str(ROOT_DIR), env=env)
    ui_proc = subprocess.Popen(ui_cmd, cwd=str(ROOT_DIR), env=env)

    try:
        while True:
            backend_rc = backend_proc.poll()
            ui_rc = ui_proc.poll()
            if backend_rc is not None:
                print(f"Backend exited with code {backend_rc}.")
                return backend_rc
            if ui_rc is not None:
                print(f"Streamlit UI exited with code {ui_rc}.")
                return ui_rc
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nShutting down...")
        return 0
    finally:
        _terminate_process(ui_proc, "Streamlit UI")
        _terminate_process(backend_proc, "FastAPI backend")


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal.default_int_handler)
    raise SystemExit(main())
