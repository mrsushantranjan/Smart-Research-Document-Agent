#!/usr/bin/env bash
set -e

PYTHON=/opt/homebrew/opt/python@3.12/libexec/bin/python3

# Create venv if missing
if [ ! -d "aiagent" ]; then
  echo "Creating virtual environment..."
  $PYTHON -m venv aiagent
fi

# Activate and install
echo "Activating virtualenv and installing dependencies..."
source aiagent/bin/activate
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

echo "Done. Activate with: source aiagent/bin/activate"
