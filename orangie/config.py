# =========================
# ORANGIE AI — CONFIG
# =========================

API_KEY = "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"
API_URL = "https://router.huggingface.co/v1/chat/completions"
MODEL   = "Qwen/Qwen2.5-Coder-32B-Instruct"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

# Agent loop
MAX_STEPS   = 8
TEMPERATURE = 0.3
MAX_TOKENS  = 4096
STEP_DELAY  = 1  # seconds between steps
CMD_TIMEOUT = 30  # seconds for shell commands
