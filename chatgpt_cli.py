#!/usr/bin/env python3
"""
ChatGPT CLI - Terminal interface for ChatGPT with memory retention
Uses OpenAI API with conversation history saved to markdown files
"""

import os
import sys
import json
import argparse
from datetime import datetime
from pathlib import Path
from openai import OpenAI

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

class ChatGPTCLI:
    def __init__(self, api_key=None, model="gpt-4o", memory_dir=None):
        """Initialize ChatGPT CLI"""
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        if not self.api_key:
            print(f"{Colors.FAIL}Error: OPENAI_API_KEY not found in environment variables{Colors.ENDC}")
            sys.exit(1)

        self.client = OpenAI(api_key=self.api_key)
        self.model = model
        self.conversation_history = []

        # Set up memory directory
        if memory_dir:
            self.memory_dir = Path(memory_dir)
        else:
            self.memory_dir = Path.home() / ".chatgpt-cli" / "conversations"

        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.current_session_file = None

        # Create session metadata file
        self.metadata_file = self.memory_dir / "sessions.json"
        self.sessions = self.load_sessions_metadata()

    def load_sessions_metadata(self):
        """Load session metadata from JSON file"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r') as f:
                return json.load(f)
        return {}

    def save_sessions_metadata(self):
        """Save session metadata to JSON file"""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.sessions, f, indent=2)

    def create_new_session(self, title=None):
        """Create a new conversation session"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        if not title:
            title = f"session_{timestamp}"

        session_id = timestamp
        filename = f"{session_id}.md"
        self.current_session_file = self.memory_dir / filename

        # Add to sessions metadata
        self.sessions[session_id] = {
            "title": title,
            "filename": filename,
            "created": datetime.now().isoformat(),
            "updated": datetime.now().isoformat(),
            "message_count": 0
        }
        self.save_sessions_metadata()

        # Create markdown file with header
        with open(self.current_session_file, 'w') as f:
            f.write(f"# ChatGPT Conversation: {title}\n\n")
            f.write(f"**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Model:** {self.model}\n\n")
            f.write("---\n\n")

        print(f"{Colors.OKGREEN}New session created: {title}{Colors.ENDC}")
        return session_id

    def load_session(self, session_id):
        """Load a previous conversation session"""
        if session_id not in self.sessions:
            print(f"{Colors.FAIL}Session not found: {session_id}{Colors.ENDC}")
            return False

        session = self.sessions[session_id]
        self.current_session_file = self.memory_dir / session["filename"]

        if not self.current_session_file.exists():
            print(f"{Colors.FAIL}Session file not found: {session['filename']}{Colors.ENDC}")
            return False

        # Parse markdown file to rebuild conversation history
        self.conversation_history = []
        with open(self.current_session_file, 'r') as f:
            content = f.read()

            # Simple parsing - look for User: and Assistant: markers
            lines = content.split('\n')
            current_role = None
            current_content = []

            for line in lines:
                if line.startswith('## User:'):
                    if current_role and current_content:
                        self.conversation_history.append({
                            "role": current_role,
                            "content": '\n'.join(current_content).strip()
                        })
                    current_role = "user"
                    current_content = []
                elif line.startswith('## Assistant:'):
                    if current_role and current_content:
                        self.conversation_history.append({
                            "role": current_role,
                            "content": '\n'.join(current_content).strip()
                        })
                    current_role = "assistant"
                    current_content = []
                elif current_role:
                    current_content.append(line)

            # Add last message
            if current_role and current_content:
                self.conversation_history.append({
                    "role": current_role,
                    "content": '\n'.join(current_content).strip()
                })

        print(f"{Colors.OKGREEN}Loaded session: {session['title']} ({len(self.conversation_history)} messages){Colors.ENDC}")
        return True

    def list_sessions(self):
        """List all saved sessions"""
        if not self.sessions:
            print(f"{Colors.WARNING}No saved sessions found{Colors.ENDC}")
            return

        print(f"\n{Colors.HEADER}Saved Sessions:{Colors.ENDC}")
        print(f"{Colors.BOLD}{'ID':<20} {'Title':<40} {'Messages':<10} {'Updated'}{Colors.ENDC}")
        print("-" * 100)

        for session_id, session in sorted(self.sessions.items(), key=lambda x: x[1]['updated'], reverse=True):
            updated = datetime.fromisoformat(session['updated']).strftime('%Y-%m-%d %H:%M')
            print(f"{session_id:<20} {session['title']:<40} {session['message_count']:<10} {updated}")
        print()

    def save_message_to_file(self, role, content):
        """Save a message to the current session file"""
        if not self.current_session_file:
            return

        with open(self.current_session_file, 'a') as f:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"## {role.capitalize()}:\n")
            f.write(f"*{timestamp}*\n\n")
            f.write(f"{content}\n\n")
            f.write("---\n\n")

        # Update session metadata
        for session_id, session in self.sessions.items():
            if session['filename'] == self.current_session_file.name:
                session['message_count'] += 1
                session['updated'] = datetime.now().isoformat()
                self.save_sessions_metadata()
                break

    def send_message(self, user_message):
        """Send a message to ChatGPT and get response"""
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })

        # Save user message to file
        self.save_message_to_file("user", user_message)

        try:
            # Call OpenAI API
            print(f"{Colors.OKCYAN}Thinking...{Colors.ENDC}")
            response = self.client.chat.completions.create(
                model=self.model,
                messages=self.conversation_history
            )

            assistant_message = response.choices[0].message.content

            # Add assistant response to history
            self.conversation_history.append({
                "role": "assistant",
                "content": assistant_message
            })

            # Save assistant response to file
            self.save_message_to_file("assistant", assistant_message)

            return assistant_message

        except Exception as e:
            error_msg = f"Error calling OpenAI API: {str(e)}"
            print(f"{Colors.FAIL}{error_msg}{Colors.ENDC}")
            return None

    def show_history(self):
        """Display conversation history"""
        if not self.conversation_history:
            print(f"{Colors.WARNING}No conversation history{Colors.ENDC}")
            return

        print(f"\n{Colors.HEADER}Conversation History:{Colors.ENDC}")
        for i, msg in enumerate(self.conversation_history, 1):
            role_color = Colors.OKBLUE if msg['role'] == 'user' else Colors.OKGREEN
            print(f"\n{role_color}[{i}] {msg['role'].upper()}:{Colors.ENDC}")
            print(msg['content'][:200] + "..." if len(msg['content']) > 200 else msg['content'])
        print()

    def clear_history(self):
        """Clear conversation history (but keep session file)"""
        self.conversation_history = []
        print(f"{Colors.OKGREEN}Conversation history cleared{Colors.ENDC}")

    def show_help(self):
        """Show help message"""
        help_text = f"""
{Colors.HEADER}ChatGPT CLI - Commands:{Colors.ENDC}

{Colors.OKBLUE}/help{Colors.ENDC}           - Show this help message
{Colors.OKBLUE}/new [title]{Colors.ENDC}    - Create new conversation session
{Colors.OKBLUE}/load <id>{Colors.ENDC}      - Load a previous session
{Colors.OKBLUE}/list{Colors.ENDC}           - List all saved sessions
{Colors.OKBLUE}/history{Colors.ENDC}        - Show current conversation history
{Colors.OKBLUE}/clear{Colors.ENDC}          - Clear conversation history
{Colors.OKBLUE}/model <name>{Colors.ENDC}   - Change model (gpt-4o, gpt-4, gpt-3.5-turbo, etc.)
{Colors.OKBLUE}/info{Colors.ENDC}           - Show current session info
{Colors.OKBLUE}/exit{Colors.ENDC} or {Colors.OKBLUE}/quit{Colors.ENDC} - Exit the CLI

Type anything else to send a message to ChatGPT.
        """
        print(help_text)

    def show_info(self):
        """Show current session information"""
        print(f"\n{Colors.HEADER}Current Session Info:{Colors.ENDC}")
        print(f"Model: {Colors.OKGREEN}{self.model}{Colors.ENDC}")
        print(f"Messages in history: {Colors.OKGREEN}{len(self.conversation_history)}{Colors.ENDC}")
        if self.current_session_file:
            print(f"Session file: {Colors.OKGREEN}{self.current_session_file.name}{Colors.ENDC}")
        else:
            print(f"Session file: {Colors.WARNING}None (use /new to create){Colors.ENDC}")
        print()

    def run(self):
        """Run the interactive CLI"""
        print(f"{Colors.HEADER}{Colors.BOLD}ChatGPT CLI{Colors.ENDC}")
        print(f"Type {Colors.OKBLUE}/help{Colors.ENDC} for commands or start chatting\n")

        # Create initial session
        self.create_new_session()

        while True:
            try:
                user_input = input(f"{Colors.OKBLUE}You:{Colors.ENDC} ").strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith('/'):
                    parts = user_input.split(maxsplit=1)
                    command = parts[0].lower()
                    args = parts[1] if len(parts) > 1 else None

                    if command in ['/exit', '/quit']:
                        print(f"{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                        break
                    elif command == '/help':
                        self.show_help()
                    elif command == '/new':
                        self.create_new_session(args)
                    elif command == '/load':
                        if args:
                            self.load_session(args)
                        else:
                            print(f"{Colors.FAIL}Usage: /load <session_id>{Colors.ENDC}")
                    elif command == '/list':
                        self.list_sessions()
                    elif command == '/history':
                        self.show_history()
                    elif command == '/clear':
                        self.clear_history()
                    elif command == '/model':
                        if args:
                            self.model = args
                            print(f"{Colors.OKGREEN}Model changed to: {self.model}{Colors.ENDC}")
                        else:
                            print(f"{Colors.FAIL}Usage: /model <model_name>{Colors.ENDC}")
                    elif command == '/info':
                        self.show_info()
                    else:
                        print(f"{Colors.FAIL}Unknown command. Type /help for available commands{Colors.ENDC}")
                    continue

                # Send message to ChatGPT
                response = self.send_message(user_input)
                if response:
                    print(f"\n{Colors.OKGREEN}Assistant:{Colors.ENDC}\n{response}\n")

            except KeyboardInterrupt:
                print(f"\n{Colors.OKGREEN}Use /exit to quit{Colors.ENDC}")
            except EOFError:
                print(f"\n{Colors.OKGREEN}Goodbye!{Colors.ENDC}")
                break
            except Exception as e:
                print(f"{Colors.FAIL}Error: {str(e)}{Colors.ENDC}")

def main():
    parser = argparse.ArgumentParser(description="ChatGPT CLI with memory retention")
    parser.add_argument('--model', default='gpt-4o', help='ChatGPT model to use (default: gpt-4o)')
    parser.add_argument('--memory-dir', help='Directory to store conversation files')
    parser.add_argument('--api-key', help='OpenAI API key (or use OPENAI_API_KEY env var)')

    args = parser.parse_args()

    cli = ChatGPTCLI(
        api_key=args.api_key,
        model=args.model,
        memory_dir=args.memory_dir
    )
    cli.run()

if __name__ == "__main__":
    main()
