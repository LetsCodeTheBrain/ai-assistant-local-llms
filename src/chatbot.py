"""
Basic Chatbot - Module 1
Simple conversational interface with OpenAI
"""

from typing import List, Dict
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style

from .core.client import AIClient
from .core.ollama_client import OllamaClient
from .core.config import config


class SimpleChatbot:
    """
    Basic chatbot with conversation history
    This is Module 1 - we'll expand this in later modules
    """

    def __init__(self, client=None):
        """Initialize chatbot"""
        if client:
            self.client = client
        elif config.use_ollama:
            self.client = OllamaClient(
                base_url=config.ollama.base_url,
                model=config.ollama.model
            )
        else:
            self.client = AIClient()
        self.console = Console()
        self.messages: List[Dict[str, str]] = []
        self.session = PromptSession()

        # System prompt that guides the AI's behavior
        self.system_prompt = """You are a helpful AI assistant. Be concise,
accurate, and friendly. If you don't know something, say so."""

        # Initialize conversation with system prompt
        self.messages.append({
            "role": "system",
            "content": self.system_prompt
        })

    def add_message(self, role: str, content: str):
        """Add a message to conversation history"""
        self.messages.append({
            "role": role,
            "content": content
        })

    def get_response(self, user_input: str) -> str:
        """
        Get AI response for user input

        Args:
            user_input: User's message

        Returns:
            AI's response
        """
        # Add user message to history
        self.add_message("user", user_input)

        try:
            # Get AI response
            response = self.client.chat(self.messages)

            # Add AI response to history
            self.add_message("assistant", response)

            return response

        except Exception as e:
            error_msg = f"Error: {str(e)}"
            self.console.print(f"[red]{error_msg}[/red]")
            return error_msg

    def get_response_stream(self, user_input: str):
        """
        Get streaming AI response

        Args:
            user_input: User's message

        Yields:
            Chunks of AI response
        """
        # Add user message to history
        self.add_message("user", user_input)

        response_text = ""

        try:
            # Stream AI response
            for chunk in self.client.chat_stream(self.messages):
                response_text += chunk
                yield chunk

            # Add complete response to history
            self.add_message("assistant", response_text)

        except Exception as e:
            error_msg = f"\n\n❌ Error: {str(e)}"
            yield error_msg

    def show_stats(self):
        """Display conversation statistics"""
        user_msgs = len([m for m in self.messages if m["role"] == "user"])
        assistant_msgs = len([m for m in self.messages if m["role"] == "assistant"])
        total_tokens = sum(self.client.count_tokens(m["content"]) for m in self.messages)

        stats = f"""
📊 **Conversation Stats**
- User messages: {user_msgs}
- Assistant messages: {assistant_msgs}
- Estimated tokens: {total_tokens}
- Model: {config.openai.model}
        """
        self.console.print(Panel(Markdown(stats), title="Statistics", border_style="cyan"))

    def clear_history(self):
        """Clear conversation history (keep system prompt)"""
        self.messages = [self.messages[0]]  # Keep only system prompt
        self.console.print("[yellow]✓ Conversation history cleared[/yellow]")

    def run(self):
        """Run the interactive chatbot"""
        # Display welcome message
        welcome = """
# 🤖 AI Assistant - Module 1

**Commands:**
- Type your message to chat
- `/stats` - Show conversation statistics
- `/clear` - Clear conversation history
- `/help` - Show this help
- `/quit` or `/exit` - Exit

Let's chat!
        """
        self.console.print(Panel(Markdown(welcome), title="Welcome", border_style="green"))

        # Custom prompt style
        prompt_style = Style.from_dict({
            'prompt': '#00aa00 bold',
        })

        # Main chat loop
        while True:
            try:
                # Get user input
                user_input = self.session.prompt(
                    "You: ",
                    style=prompt_style
                ).strip()

                if not user_input:
                    continue

                # Handle commands
                if user_input.startswith("/"):
                    if user_input in ["/quit", "/exit"]:
                        self.console.print("\n[yellow]👋 Goodbye![/yellow]")
                        break
                    elif user_input == "/stats":
                        self.show_stats()
                        continue
                    elif user_input == "/clear":
                        self.clear_history()
                        continue
                    elif user_input == "/help":
                        self.console.print(Panel(Markdown(welcome), title="Help"))
                        continue
                    else:
                        self.console.print("[red]Unknown command. Type /help for available commands.[/red]")
                        continue

                # Get AI response (streaming)
                self.console.print("\n[cyan]Assistant:[/cyan] ", end="")

                for chunk in self.get_response_stream(user_input):
                    self.console.print(chunk, end="")

                self.console.print("\n")  # New line after response

            except KeyboardInterrupt:
                self.console.print("\n\n[yellow]👋 Goodbye![/yellow]")
                break
            except EOFError:
                self.console.print("\n\n[yellow]👋 Goodbye![/yellow]")
                break
            except Exception as e:
                self.console.print(f"\n[red]Error: {e}[/red]")
