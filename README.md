# ChatGPT CLI

A powerful terminal interface for ChatGPT with persistent memory retention using markdown files.

## Features

- **OpenAI API Integration** - Works with ChatGPT via OpenAI API (requires API key or subscription)
- **Memory Retention** - All conversations saved to markdown files
- **Session Management** - Create, load, and manage multiple conversation sessions
- **Model Selection** - Switch between different ChatGPT models (gpt-4o, gpt-4, gpt-3.5-turbo, etc.)
- **Color-coded Interface** - Easy-to-read terminal output
- **Full History** - View and manage conversation history
- **Export-friendly** - Conversations stored as readable markdown files

## Installation

### 1. Navigate to the project directory:
```bash
cd /home/panda/Documents/PythonScripts/ChatGPT-CLI
```

### 2. Set up your OpenAI API Key:

Add your OpenAI API key to `~/.bashrc`:
```bash
echo 'export OPENAI_API_KEY="your-api-key-here"' >> ~/.bashrc
source ~/.bashrc
```

Get your API key from: https://platform.openai.com/api-keys

### 3. Virtual environment and dependencies are already set up!

The virtual environment (`chatgpt_venv`) is already created and dependencies installed.

## Usage

### Basic Usage

Run the ChatGPT CLI:
```bash
./chatgpt.sh
```

Or with custom model:
```bash
./chatgpt.sh --model gpt-4
```

Or specify custom memory directory:
```bash
./chatgpt.sh --memory-dir ~/my-chatgpt-conversations
```

### Available Commands

Once inside the CLI, you can use these commands:

- `/help` - Show help message with all commands
- `/new [title]` - Create a new conversation session
- `/load <id>` - Load a previous session
- `/list` - List all saved sessions
- `/history` - Show current conversation history
- `/clear` - Clear conversation history (keeps session file)
- `/model <name>` - Change ChatGPT model
- `/info` - Show current session information
- `/exit` or `/quit` - Exit the CLI

### Example Session

```
$ ./chatgpt.sh

ChatGPT CLI
Type /help for commands or start chatting

New session created: session_20251205_201530

You: Hello! What can you help me with?

Thinking...