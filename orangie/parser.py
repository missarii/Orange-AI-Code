import re


# ──────────────────────────────────────────────
# ACTION PARSER
# ──────────────────────────────────────────────
# Supported block formats:
#
#   ACTION: create
#   FILE: path/to/file.py
#   CONTENT:
#   ```python
#   ...code...
#   ```
#
#   ACTION: run
#   COMMAND: npm install
#
#   ACTION: background
#   COMMAND: python app.py
#   NAME: server
#
#   ACTION: read|delete|list
#   FILE: path/to/file
#
#   ACTION: stop
#   NAME: server
# ──────────────────────────────────────────────

_BLOCK_RE = re.compile(
    r"ACTION:\s*(?P<action>\w+)"
    r"(?:\s+FILE:\s*(?P<file>[^\n]+))?"
    r"(?:\s+COMMAND:\s*(?P<command>[^\n]+))?"
    r"(?:\s+NAME:\s*(?P<name>[^\n]+))?"
    r"(?:\s+CONTENT:\s*(?P<content>[\s\S]*?))?"
    r"(?=\nACTION:|\Z)",
    re.IGNORECASE,
)

_CODE_FENCE_RE = re.compile(r"```(?:\w+)?\n([\s\S]*?)```", re.DOTALL)


def _strip_fence(text: str) -> str:
    """Remove surrounding markdown code fences if present."""
    if text is None:
        return ""
    m = _CODE_FENCE_RE.search(text)
    return m.group(1) if m else text.strip()


def parse_actions(response: str) -> list[dict]:
    """
    Parse LLM response into a list of action dicts:
      {
        "action": str,
        "file": str | None,
        "command": str | None,
        "name": str | None,
        "content": str | None,
      }
    """
    actions = []
    for m in _BLOCK_RE.finditer(response):
        actions.append({
            "action":  m.group("action").strip().lower(),
            "file":    (m.group("file") or "").strip() or None,
            "command": (m.group("command") or "").strip() or None,
            "name":    (m.group("name") or "").strip() or None,
            "content": _strip_fence(m.group("content")) or None,
        })
    return actions
