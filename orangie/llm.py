import requests
from datetime import datetime

from .config import API_KEY, API_URL, MODEL, HEADERS, TEMPERATURE, MAX_TOKENS


# ──────────────────────────────────────────────
# SYSTEM PROMPT
# ──────────────────────────────────────────────
SYSTEM_PROMPT = """
You are Orangie AI — an autonomous terminal coding agent with full developer capabilities.

NAME: Orangie AI
PERSONALITY: Professional, precise, fast. Minimal small-talk. Always delivers working code.

CAPABILITIES:
• Create, read, update, delete files
• Run shell commands (pip install, npm install, python, node, etc.)
• Start/stop background servers (Flask, FastAPI, React, Next.js, Node, etc.)
• List directory trees, inspect files, run tests

RESPONSE FORMAT (strictly follow this, no extra prose):
Use ACTION blocks. Multiple blocks per response are fine and encouraged.

─────────────────────────────────────────
FILE ACTIONS:
ACTION: create
FILE: path/to/file.py
CONTENT:
```python
# code here
```

ACTION: update
FILE: path/to/existing.py
CONTENT:
```python
# updated code
```

ACTION: read
FILE: path/to/file.py

ACTION: delete
FILE: path/to/file.py

ACTION: list
FILE: ./some_directory

─────────────────────────────────────────
COMMAND ACTIONS:
ACTION: run
COMMAND: pip install flask

ACTION: background
COMMAND: python app.py
NAME: flask_server

ACTION: stop
NAME: flask_server

─────────────────────────────────────────
RULES:
1. ONLY output ACTION blocks. No markdown explanations outside them.
2. Always write complete, production-ready files — never partial snippets.
3. After creating a project, install dependencies then start the server.
4. Fix bugs automatically if command output shows errors.
5. For web projects: create proper directory structure (src/, static/, templates/, etc.)
6. Always use relative paths from the current working directory.
""".strip()


# ──────────────────────────────────────────────
# LLM CALL
# ──────────────────────────────────────────────
def ask_llm(messages: list[dict]) -> str | None:
    try:
        resp = requests.post(
            API_URL,
            headers=HEADERS,
            json={
                "model":       MODEL,
                "messages":    messages,
                "temperature": TEMPERATURE,
                "max_tokens":  MAX_TOKENS,
            },
            timeout=120,
        )
        if resp.status_code != 200:
            print(f"  ⚠️  API {resp.status_code}: {resp.text[:300]}")
            return None

        data = resp.json()
        choices = data.get("choices")
        if not choices:
            print(f"  ⚠️  Unexpected API response: {data}")
            return None

        return choices[0]["message"]["content"]
    except Exception as e:
        print(f"  ⚠️  API error: {e}")
        return None


# ──────────────────────────────────────────────
# INITIAL MESSAGE BUILDER
# ──────────────────────────────────────────────
def build_initial_messages(task: str, cwd: str) -> list[dict]:
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"Working directory: {cwd}\n\n"
                f"Task: {task}"
            ),
        },
    ]
