# 🔶 Orangie AI

> Autonomous terminal coding agent powered by **Qwen2.5-Coder-32B** via HuggingFace.

---

## Project Structure

```
orangie-ai/
├── main.py              ← CLI entry point (REPL + one-shot)
├── run.sh               ← Bootstrap script (venv + launch)
├── requirements.txt
└── orangie/
    ├── __init__.py
    ├── config.py        ← API keys, model, constants
    ├── llm.py           ← LLM call + system prompt
    ├── agent.py         ← Core reasoning loop
    ├── parser.py        ← ACTION block parser
    └── tools.py         ← File I/O + shell execution
```

---

## Quick Start

```bash
# One command — creates venv, installs deps, launches agent
chmod +x run.sh
./run.sh
```

Or manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

---

## Usage

**Interactive REPL:**
```
🔶 You › Create a Flask hello-world app and run it on port 5000
🔶 You › Build a React todo app with Vite
🔶 You › Fix the bugs in app.py and run tests
🔶 You › exit
```

**One-shot task:**
```bash
./run.sh "Write a FastAPI CRUD API with SQLite"
```

---

## Supported Actions

| Action | Description |
|--------|-------------|
| `create` / `update` | Write a file |
| `read` | Read and feed file content back to LLM |
| `delete` | Remove a file |
| `list` | Print directory tree |
| `run` | Run a shell command (npm install, pytest, etc.) |
| `background` | Launch a long-running server process |
| `stop` | Stop a named background process |

---

## Config

Edit `orangie/config.py` to change:
- `API_KEY` — your HuggingFace token
- `MODEL` — any model available on HF Inference API
- `MAX_STEPS` — agent iterations (default 8)
- `MAX_TOKENS` — max tokens per LLM call (default 4096)
