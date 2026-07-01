#!/usr/bin/env bash
# ─────────────────────────────────────────────
#  Orangie AI — Bootstrap Script
#  Creates a virtual environment and installs
#  dependencies, then launches the agent.
# ─────────────────────────────────────────────
set -e

VENV_DIR=".venv"
PYTHON="${VENV_DIR}/bin/python"
PIP="${VENV_DIR}/bin/pip"

echo ""
echo "╔══════════════════════════════════════════════════╗"
echo "║         🔶  Orangie AI  —  Setup                ║"
echo "╚══════════════════════════════════════════════════╝"
echo ""

# 1. Create venv — or recreate it if the interpreter is missing/broken
if [ ! -d "$VENV_DIR" ]; then
    echo "  Creating virtual environment…"
    python3 -m venv "$VENV_DIR"
    echo "  ✅  Virtual environment created at $VENV_DIR"
elif [ ! -x "$PYTHON" ]; then
    echo "  ⚠️  Broken venv detected — recreating…"
    rm -rf "$VENV_DIR"
    python3 -m venv "$VENV_DIR"
    echo "  ✅  Virtual environment recreated at $VENV_DIR"
else
    echo "  ✅  Virtual environment already exists"
fi

# 2. Install / upgrade dependencies
echo ""
echo "  Installing dependencies…"
"$PIP" install --quiet --upgrade pip
"$PIP" install --quiet -r requirements.txt
echo "  ✅  Dependencies installed"

# 3. Launch
echo ""
echo "  🚀 Starting Orangie AI…"
echo ""
"$PYTHON" main.py "$@"
