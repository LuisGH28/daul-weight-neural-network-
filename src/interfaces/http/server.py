#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Live Dashboard Server
=====================
Runs bullinaria_neuroevo_live.py as a subprocess and streams its
JSON events to the browser via Server-Sent Events (SSE).

Usage:
  python src/interfaces/http/server.py --train data/optdigits.tra --test data/optdigits.tes \
      --generations 50 --max-epochs 500

Then open:
  http://localhost:8765/
"""

import argparse
import json
import mimetypes
import subprocess
import sys
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path


# ─────────────────────────────────────────────────────────────────────────────
# Paths
# ─────────────────────────────────────────────────────────────────────────────

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DASHBOARD_DIR = PROJECT_ROOT / "dashboard"
DASHBOARD_INDEX = DASHBOARD_DIR / "index.html"
CLI_SCRIPT = PROJECT_ROOT / "src" / "interfaces" / "cli" / "bullinaria_neuroevo_live.py"


# ─────────────────────────────────────────────────────────────────────────────
# Global state
# ─────────────────────────────────────────────────────────────────────────────

_events: list[str] = []
_events_lock = threading.Lock()

_subscribers: list[list[str]] = []
_subs_lock = threading.Lock()

_done = threading.Event()


# ─────────────────────────────────────────────────────────────────────────────
# Event broadcasting
# ─────────────────────────────────────────────────────────────────────────────

def _broadcast(line: str) -> None:
    """Store event and fan it out to all connected SSE clients."""
    with _events_lock:
        _events.append(line)

    with _subs_lock:
        for q in list(_subscribers):
            try:
                q.append(line)
            except Exception:
                pass


def _run_script(cmd: list[str]) -> None:
    """Run the neuroevolution script and stream stdout lines as events."""
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )

    def consume_stderr() -> None:
        if proc.stderr is None:
            return
        for err_line in proc.stderr:
            err_line = err_line.rstrip()
            if err_line:
                _broadcast(json.dumps({
                    "type": "server_log",
                    "stream": "stderr",
                    "message": err_line
                }))

    stderr_thread = threading.Thread(target=consume_stderr, daemon=True)
    stderr_thread.start()

    if proc.stdout is not None:
        for line in proc.stdout:
            line = line.rstrip()
            if line:
                _broadcast(line)

    proc.wait()
    _done.set()
    _broadcast(json.dumps({
        "type": "server_done",
        "returncode": proc.returncode
    }))


# ─────────────────────────────────────────────────────────────────────────────
# Static files
# ─────────────────────────────────────────────────────────────────────────────

def _safe_dashboard_path(url_path: str) -> Path | None:
    """
    Maps /dashboard/... to a safe file path inside DASHBOARD_DIR.
    Prevents path traversal.
    """
    relative = url_path.removeprefix("/dashboard/").strip()
    target = (DASHBOARD_DIR / relative).resolve()

    try:
        target.relative_to(DASHBOARD_DIR.resolve())
    except ValueError:
        return None

    return target


def _guess_content_type(path: Path) -> str:
    content_type, _ = mimetypes.guess_type(path.name)
    return content_type or "application/octet-stream"


# ─────────────────────────────────────────────────────────────────────────────
# HTTP handler
# ─────────────────────────────────────────────────────────────────────────────

class Handler(BaseHTTPRequestHandler):

    def log_message(self, fmt: str, *args) -> None:
        pass

    def do_GET(self) -> None:
        path = self.path.split("?", 1)[0]

        # Root / dashboard entry
        if path in ("/", "/dashboard", "/dashboard/"):
            self._serve_file(DASHBOARD_INDEX)
            return

        # Static dashboard assets
        if path.startswith("/dashboard/"):
            target = _safe_dashboard_path(path)
            if target is None or not target.exists() or not target.is_file():
                self.send_error(HTTPStatus.NOT_FOUND, "Dashboard asset not found")
                return
            self._serve_file(target)
            return

        # SSE events
        if path == "/events":
            self._serve_sse()
            return

        self.send_error(HTTPStatus.NOT_FOUND, "Not found")

    def _serve_file(self, file_path: Path) -> None:
        if not file_path.exists() or not file_path.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, f"File not found: {file_path.name}")
            return

        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", _guess_content_type(file_path))
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _serve_sse(self) -> None:
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()

        q: list[str] = []
        with _subs_lock:
            _subscribers.append(q)

        # Replay buffered events
        with _events_lock:
            buffered = list(_events)

        try:
            for line in buffered:
                self.wfile.write(f"data: {line}\n\n".encode("utf-8"))
                self.wfile.flush()

            while True:
                if q:
                    line = q.pop(0)
                    self.wfile.write(f"data: {line}\n\n".encode("utf-8"))
                    self.wfile.flush()
                elif _done.is_set():
                    break
                else:
                    time.sleep(0.05)
        except (BrokenPipeError, ConnectionResetError):
            pass
        finally:
            with _subs_lock:
                try:
                    _subscribers.remove(q)
                except ValueError:
                    pass


# ─────────────────────────────────────────────────────────────────────────────
# Main
# ─────────────────────────────────────────────────────────────────────────────

def main() -> None:
    ap = argparse.ArgumentParser(
        description="Live dashboard server for Bullinaria neuroevolution"
    )
    ap.add_argument("--train", required=True)
    ap.add_argument("--test", required=True)
    ap.add_argument("--generations", type=int, default=50)
    ap.add_argument("--pop-size", type=int, default=100)
    ap.add_argument("--max-epochs", type=int, default=500)
    ap.add_argument("--no-dual", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--verbose-indiv", type=int, default=3)
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()

    if not DASHBOARD_INDEX.exists():
        raise FileNotFoundError(f"Dashboard not found: {DASHBOARD_INDEX}")

    if not CLI_SCRIPT.exists():
        raise FileNotFoundError(f"CLI script not found: {CLI_SCRIPT}")

    cmd = [
        sys.executable, str(CLI_SCRIPT),
        "--train", args.train,
        "--test", args.test,
        "--generations", str(args.generations),
        "--pop-size", str(args.pop_size),
        "--max-epochs", str(args.max_epochs),
        "--seed", str(args.seed),
        "--verbose-indiv", str(args.verbose_indiv),
    ]
    if args.no_dual:
        cmd.append("--no-dual")

    t = threading.Thread(target=_run_script, args=(cmd,), daemon=True)
    t.start()

    server = HTTPServer(("localhost", args.port), Handler)
    url = f"http://localhost:{args.port}/"

    print(f"\n  Dashboard: {url}")
    print(
        f"  Generaciones: {args.generations} | "
        f"Población: {args.pop_size} | "
        f"Max épocas: {args.max_epochs}"
    )
    print("  Abre el link en tu navegador y el dashboard se actualiza solo.\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServidor detenido.")


if __name__ == "__main__":
    main()