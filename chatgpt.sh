#!/bin/bash
# ChatGPT CLI Launcher Script

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Load environment variables from .bashrc (for OPENAI_API_KEY)
if [ -f "$HOME/.bashrc" ]; then
    source "$HOME/.bashrc"
fi

# Check if OPENAI_API_KEY is set
if [ -z "$OPENAI_API_KEY" ]; then
    echo "Error: OPENAI_API_KEY not found in environment variables"
    echo "Please add your OpenAI API key to ~/.bashrc:"
    echo "  export OPENAI_API_KEY='your-api-key-here'"
    exit 1
fi

# Activate virtual environment and run the CLI
cd "$SCRIPT_DIR"
source chatgpt_venv/bin/activate
python3 chatgpt_cli.py "$@"
