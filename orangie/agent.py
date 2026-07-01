import os
import time

from .config import MAX_STEPS, STEP_DELAY, CMD_TIMEOUT
from .llm    import ask_llm, build_initial_messages
from .parser import parse_actions
from .tools  import (
    read_file, write_file, delete_file, list_files,
    run_command, run_background, stop_process, list_running,
    running_processes, running_ports,
)


# ──────────────────────────────────────────────
# HELPERS
# ──────────────────────────────────────────────

def _print_step(step: int, project: str) -> None:
    bar = "─" * 54
    print(f"\n{bar}")
    print(f"  🔶 ORANGIE AI  ·  {project}  ·  Step {step}/{MAX_STEPS}")
    print(f"{bar}")


def _validate_content(content: str | None) -> bool:
    return bool(content and len(content.strip()) > 10)


def _status_bar() -> None:
    """Print a one-line status of running processes after each step."""
    if not running_processes:
        return
    parts = []
    for name in running_processes:
        port = running_ports.get(name)
        parts.append(f"{name} @ http://localhost:{port}" if port else name)
    print(f"\n  🟢 Running: {' · '.join(parts)}")


# ──────────────────────────────────────────────
# ACTION EXECUTOR
# ──────────────────────────────────────────────

def _execute(act: dict, messages: list[dict]) -> None:
    action  = act["action"]
    file_   = act.get("file")
    command = act.get("command")
    name    = act.get("name") or "server"
    content = act.get("content")

    label = file_ or command or name or "—"
    print(f"  ▶ {action.upper():<12} {label}")

    if action in ("create", "update"):
        if _validate_content(content):
            result = write_file(file_, content)
            print(f"    {result}")
        else:
            print(f"    ⚠️  Content too short — skipping {file_}")

    elif action == "read":
        text = read_file(file_)
        preview = text[:600] + ("…" if len(text) > 600 else "")
        print(f"    📄 {file_}\n{preview}")
        messages.append({"role": "user", "content": f"File content of {file_}:\n{text[:3000]}"})

    elif action == "delete":
        print(f"    {delete_file(file_)}")

    elif action == "list":
        target = file_ or "."
        tree   = list_files(target)
        print(f"    📂 {target}/\n{tree}")
        messages.append({"role": "user", "content": f"Directory listing of {target}:\n{tree}"})

    elif action == "run":
        cmd    = command or file_ or ""
        output = run_command(cmd, timeout=CMD_TIMEOUT)
        short  = output[:1200] + ("…" if len(output) > 1200 else "")
        print(f"    {short}")
        messages.append({"role": "user", "content": f"Command `{cmd}` output:\n{output}"})

    elif action == "background":
        cmd    = command or file_ or ""
        result = run_background(cmd, name)
        print(f"    {result}")
        # Give the server a moment to start printing its logs before next step
        time.sleep(2)

    elif action == "stop":
        print(f"    {stop_process(name)}")

    elif action in ("ps", "status"):
        print(list_running())

    else:
        print(f"    ⚠️  Unknown action: {action}")


# ──────────────────────────────────────────────
# AGENT LOOP
# ──────────────────────────────────────────────

def run_agent(task: str) -> None:
    cwd     = os.getcwd()
    project = os.path.basename(cwd) or cwd

    messages = build_initial_messages(task, cwd)

    for step in range(1, MAX_STEPS + 1):
        _print_step(step, project)

        print("  🤔 Thinking…")
        response = ask_llm(messages)

        if not response:
            print("  ❌ No response from LLM. Stopping.")
            break

        actions = parse_actions(response)

        if not actions:
            # LLM replied with plain text — display and stop
            print("\n  💬 Orangie AI:\n")
            for line in response.strip().splitlines():
                print(f"  {line}")
            print()
            break

        print(f"  📋 {len(actions)} action(s) parsed\n")

        for act in actions:
            _execute(act, messages)

        # Print running-processes status bar
        _status_bar()

        # Keep assistant turn in history
        messages.append({"role": "assistant", "content": response})

        # Feedback prompt to continue or fix
        messages.append({
            "role": "user",
            "content": (
                "Review the output above. Fix any errors, install missing packages, "
                "continue building, and verify the result. Stop only when everything works."
            ),
        })

        time.sleep(STEP_DELAY)

    print("\n" + "─" * 54)
    print("  ✅  Agent run complete.")
    _status_bar()
    print("─" * 54 + "\n")
