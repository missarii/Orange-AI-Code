#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════╗
║            🔶  O R A N G I E  A I           ║
║      Autonomous Terminal Coding Agent        ║
╚══════════════════════════════════════════════╝

Usage:
  python main.py               — interactive REPL
  python main.py "your task"   — one-shot task
"""

import os
import sys
import signal

from orangie.agent import run_agent
from orangie.tools import cleanup_all


# ──────────────────────────────────────────────
# BANNER
# ──────────────────────────────────────────────
BANNER = r"""
╔══════════════════════════════════════════════════════╗
║                                                      ║
║    🔶  O R A N G I E   A I                           ║
║    Autonomous Terminal Coding Agent                  ║
║    Developed by Missari                              ║
║                                                      ║
║    Commands:  exit · quit · clear · help · pwd       ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
"""

HELP_TEXT = """
┌──────────────────────────────────────────────────────┐
│  Orangie AI  ·  Usage Examples                       │
├──────────────────────────────────────────────────────┤
│  Create a Flask hello-world app and run it           │
│  Build a React todo app with Vite                    │
│  Write a FastAPI server with SQLite DB               │
│  Fix the bugs in app.py and test it                  │
│  List all files and explain the project structure    │
│  Install all requirements and start the server       │
│                                                      │
│  Special commands:                                   │
│    exit / quit  →  leave Orangie AI                  │
│    clear        →  clear the screen                  │
│    pwd          →  show current working directory    │
│    cd <path>    →  change working directory          │
│    help         →  show this message                 │
└──────────────────────────────────────────────────────┘
"""


# ──────────────────────────────────────────────
# SIGNAL HANDLER
# ──────────────────────────────────────────────
def _handle_sigint(sig, frame):
    print("\n\n  🔶 Interrupted. Cleaning up…")
    cleanup_all()
    sys.exit(0)


signal.signal(signal.SIGINT, _handle_sigint)


# ──────────────────────────────────────────────
# PROJECT FOLDER PICKER
# ──────────────────────────────────────────────
def _list_local_dirs(base: str) -> list[str]:
    """Return visible subdirectory names in base, sorted."""
    try:
        skip = {".venv", "venv", "__pycache__", ".git", "node_modules", ".mypy_cache"}
        return sorted(
            d for d in os.listdir(base)
            if os.path.isdir(os.path.join(base, d)) and d not in skip and not d.startswith(".")
        )
    except Exception:
        return []


def pick_project_folder() -> str:
    """
    Ask the user where to run the task.
    Returns an absolute path to the chosen/created directory.
    Automatically changes os.getcwd() to that path.
    """
    base = os.getcwd()
    existing_dirs = _list_local_dirs(base)

    print()
    print("  ╔════════════════════════════════════════════╗")
    print("  ║  📁  Project Workspace                     ║")
    print("  ╚════════════════════════════════════════════╝")
    print(f"  Current directory: {base}\n")

    print("  Where should Orangie AI work?\n")
    print("    [1]  ✨ Create a new project folder")
    print("    [2]  📂 Use an existing folder")
    print("    [3]  📌 Stay in the current directory")

    if existing_dirs:
        print(f"\n  Existing folders here: {', '.join(existing_dirs[:8])}")
        if len(existing_dirs) > 8:
            print(f"  … and {len(existing_dirs) - 8} more")

    print()

    while True:
        choice = input("  Choice [1/2/3] › ").strip()

        # ── NEW FOLDER ──
        if choice == "1":
            print()
            name = input("  📁 New folder name › ").strip()
            if not name:
                print("  ⚠️  Name cannot be empty. Try again.\n")
                continue
            # Sanitise: spaces → hyphens, lowercase
            name = name.replace(" ", "-").strip("-")
            path = os.path.join(base, name)
            os.makedirs(path, exist_ok=True)
            os.chdir(path)
            print(f"\n  ✅  Created & switched to: {path}\n")
            return path

        # ── EXISTING FOLDER ──
        elif choice == "2":
            if not existing_dirs:
                print("  ⚠️  No subdirectories found. Choose 1 or 3.\n")
                continue
            print()
            for i, d in enumerate(existing_dirs, 1):
                print(f"    [{i}]  {d}")
            print()
            sel = input(f"  Choose [1–{len(existing_dirs)}] or type a path › ").strip()

            # Numeric pick
            if sel.isdigit():
                idx = int(sel) - 1
                if 0 <= idx < len(existing_dirs):
                    path = os.path.join(base, existing_dirs[idx])
                    os.chdir(path)
                    print(f"\n  ✅  Switched to: {path}\n")
                    return path
                else:
                    print("  ⚠️  Out of range. Try again.\n")
                    continue

            # Arbitrary path
            elif sel:
                path = os.path.abspath(sel)
                if os.path.isdir(path):
                    os.chdir(path)
                    print(f"\n  ✅  Switched to: {path}\n")
                    return path
                else:
                    print(f"  ⚠️  Not a directory: {path}\n")
                    continue
            else:
                continue

        # ── CURRENT DIR ──
        elif choice == "3":
            print(f"\n  📌  Staying in: {base}\n")
            return base

        else:
            print("  ⚠️  Please enter 1, 2, or 3.\n")


# ──────────────────────────────────────────────
# REPL PROMPT
# ──────────────────────────────────────────────
def _prompt() -> str:
    """Build context-aware prompt showing current project folder."""
    folder = os.path.basename(os.getcwd()) or os.getcwd()
    return f"🔶 [{folder}] › "


# ──────────────────────────────────────────────
# REPL
# ──────────────────────────────────────────────
def repl():
    print(BANNER)

    while True:
        try:
            user_input = input(_prompt()).strip()
        except EOFError:
            break

        if not user_input:
            continue

        lower = user_input.lower()

        # ── Built-in commands ──────────────────
        if lower in ("exit", "quit"):
            print("\n  Goodbye! 🔶\n")
            cleanup_all()
            break

        if lower == "clear":
            print("\033[2J\033[H", end="")
            print(BANNER)
            continue

        if lower == "help":
            print(HELP_TEXT)
            continue

        if lower == "pwd":
            print(f"\n  📌  {os.getcwd()}\n")
            continue

        if lower.startswith("cd "):
            path = user_input[3:].strip()
            path = os.path.expanduser(path)
            path = os.path.abspath(path)
            if os.path.isdir(path):
                os.chdir(path)
                print(f"\n  📌  Switched to: {path}\n")
            else:
                print(f"\n  ⚠️  Not a directory: {path}\n")
            continue

        # ── Ask where to work before each task ──
        pick_project_folder()

        # Run the agent in the chosen directory
        run_agent(user_input)


# ──────────────────────────────────────────────
# ENTRY POINT
# ──────────────────────────────────────────────
def main():
    if len(sys.argv) > 1:
        # One-shot mode: python main.py "build a flask app"
        task = " ".join(sys.argv[1:])
        print(BANNER)
        pick_project_folder()
        print(f"  🔶 Task: {task}\n")
        run_agent(task)
        cleanup_all()
    else:
        repl()


if __name__ == "__main__":
    main()
