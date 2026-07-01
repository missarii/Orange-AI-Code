import os
import re
import subprocess
import threading
import time

# Track created files and running background processes
created_files: set = set()
running_processes: dict = {}  # name -> subprocess.Popen
running_ports: dict = {}       # name -> port number


# ──────────────────────────────────────────────
# PORT DETECTION
# ──────────────────────────────────────────────
_PORT_PATTERNS = [
    re.compile(r"--port[= ](\d+)"),          # --port 5000 / --port=5000
    re.compile(r"-p[= ](\d+)"),              # -p 5000
    re.compile(r":(\d{4,5})"),               # :5000
    re.compile(r"port[= \"']+(\d{4,5})", re.IGNORECASE),  # port=5000
]

_FRAMEWORK_DEFAULTS = {
    "flask":    5000,
    "uvicorn":  8000,
    "fastapi":  8000,
    "gunicorn": 8000,
    "django":   8000,
    "node":     3000,
    "npm":      3000,
    "vite":     5173,
    "next":     3000,
    "streamlit": 8501,
    "gradio":   7860,
    "tornado":  8888,
}


def _detect_port(command: str) -> int | None:
    """Try to detect the port a command will use."""
    for pat in _PORT_PATTERNS:
        m = pat.search(command)
        if m:
            return int(m.group(1))

    cmd_lower = command.lower()
    for keyword, port in _FRAMEWORK_DEFAULTS.items():
        if keyword in cmd_lower:
            return port

    return None


def _watch_for_port(proc: subprocess.Popen, name: str, hint_port: int | None) -> None:
    """
    Stream background process output to terminal.
    If we spot a running message with a URL, highlight it.
    Also uses hint_port if we already know the port.
    """
    url_announced = False

    # Patterns that indicate a server is ready
    _READY_RE = re.compile(
        r"(running on|listening on|started on|serving at|local\s*:)\s*(https?://\S+|\*:\d+|\d+\.\d+\.\d+\.\d+:\d+)",
        re.IGNORECASE,
    )
    _PORT_IN_LOG_RE = re.compile(r":(\d{4,5})\b")

    for line in proc.stdout:
        stripped = line.rstrip()
        print(f"  [{name}] {stripped}")

        if not url_announced:
            # Try to find URL in log line
            m = _READY_RE.search(stripped)
            if m:
                url_str = m.group(2).strip("*").strip()
                if not url_str.startswith("http"):
                    url_str = f"http://localhost:{url_str.lstrip(':')}"
                _announce_url(name, url_str)
                url_announced = True

            # Fallback: port number appears in log
            elif hint_port and re.search(rf"\b{hint_port}\b", stripped):
                _announce_url(name, f"http://localhost:{hint_port}")
                url_announced = True

    # After stdout closes, if we still have a hint and never announced, show it
    if not url_announced and hint_port:
        _announce_url(name, f"http://localhost:{hint_port}")


def _announce_url(name: str, url: str) -> None:
    bar = "─" * 54
    print(f"\n  {bar}")
    print(f"  🌐  Server running!  →  {url}")
    print(f"  📛  Process name:       {name}")
    print(f"  {bar}\n")


# ──────────────────────────────────────────────
# FILE OPERATIONS
# ──────────────────────────────────────────────

def read_file(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"READ ERROR: {e}"


def write_file(path: str, content: str) -> str:
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    created_files.add(path)
    return f"✅ File written: {path}"


def delete_file(path: str) -> str:
    if os.path.exists(path):
        os.remove(path)
        created_files.discard(path)
        return f"🗑️  Deleted: {path}"
    return f"⚠️  File not found: {path}"


def list_files(dir_path: str = ".") -> str:
    try:
        entries = []
        skip = {"__pycache__", ".git", "node_modules", "venv", ".venv", ".mypy_cache"}
        for root, dirs, files in os.walk(dir_path):
            dirs[:] = [d for d in sorted(dirs) if d not in skip]
            level = root.replace(dir_path, "").count(os.sep)
            indent = "  " * level
            entries.append(f"{indent}{os.path.basename(root)}/")
            sub = "  " * (level + 1)
            for f in sorted(files):
                entries.append(f"{sub}{f}")
        return "\n".join(entries) if entries else "(empty)"
    except Exception as e:
        return f"LIST ERROR: {e}"


# ──────────────────────────────────────────────
# SHELL / PROCESS
# ──────────────────────────────────────────────

def run_command(command: str, timeout: int = 30, cwd: str | None = None) -> str:
    try:
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        out = result.stdout.strip()
        err = result.stderr.strip()
        lines = []
        if out:
            lines.append(f"STDOUT:\n{out}")
        if err:
            lines.append(f"STDERR:\n{err}")
        lines.append(f"EXIT CODE: {result.returncode}")
        return "\n".join(lines)
    except subprocess.TimeoutExpired:
        return "⚠️  Command timed out"
    except Exception as e:
        return f"CMD ERROR: {e}"


def run_background(command: str, name: str = "server", cwd: str | None = None) -> str:
    """Launch a long-running process in the background and display its port."""
    if name in running_processes:
        running_processes[name].terminate()
        time.sleep(0.3)

    hint_port = _detect_port(command)

    try:
        proc = subprocess.Popen(
            command,
            shell=True,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,   # merge stderr → stdout so we catch all logs
            text=True,
            bufsize=1,
        )
        running_processes[name] = proc
        if hint_port:
            running_ports[name] = hint_port

        # Start watcher thread
        threading.Thread(
            target=_watch_for_port,
            args=(proc, name, hint_port),
            daemon=True,
        ).start()

        msg = f"🚀 Process '{name}' started (PID {proc.pid})"
        if hint_port:
            msg += f"  —  expected port {hint_port}"
        return msg

    except Exception as e:
        return f"BG ERROR: {e}"


def stop_process(name: str) -> str:
    if name in running_processes:
        running_processes[name].terminate()
        del running_processes[name]
        running_ports.pop(name, None)
        return f"🛑 Stopped '{name}'"
    return f"⚠️  Process '{name}' not found"


def cleanup_all() -> None:
    for name in list(running_processes.keys()):
        stop_process(name)


def list_running() -> str:
    """Return a summary of all background processes and their ports."""
    if not running_processes:
        return "  No background processes running."
    lines = ["  Running processes:"]
    for name, proc in running_processes.items():
        port = running_ports.get(name)
        url  = f"http://localhost:{port}" if port else "—"
        lines.append(f"    • {name}  (PID {proc.pid})  →  {url}")
    return "\n".join(lines)
