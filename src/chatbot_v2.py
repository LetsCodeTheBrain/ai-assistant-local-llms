"""
Enhanced Chatbot - Module 2
With advanced conversation management and context optimization
"""

from typing import List, Dict
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style

from .core.client import AIClient
from .core.ollama_client import OllamaClient
from .core.config import config
from .memory.conversation_manager import ConversationManager, PruningStrategy


class EnhancedChatbot:
    """
    Enhanced chatbot with advanced conversation management
    Module 2: Context optimization and intelligent pruning
    """

    def __init__(self, client=None):
        """Initialize enhanced chatbot"""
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
        self.session = PromptSession()

        # Initialize conversation manager
        model_name = config.ollama.model if config.use_ollama else config.openai.model
        self.conv_manager = ConversationManager(
            model=model_name,
            context_limit=8192,  # Adjust based on model
            response_token_reserve=1000,
            pruning_strategy=PruningStrategy.PRIORITY_BASED
        )

        # System prompt
        self.system_prompt = """You are a helpful AI assistant. Be concise,
accurate, and friendly. If you don't know something, say so."""

        # Add system prompt to conversation
        self.conv_manager.add_message(
            role="system",
            content=self.system_prompt,
            importance_score=1.0  # Highest importance
        )

    def get_response(self, user_input: str) -> str:
        """
        Get AI response for user input

        Args:
            user_input: User's message

        Returns:
            AI's response
        """
        # Add user message
        self.conv_manager.add_message(
            role="user",
            content=user_input,
            importance_score=0.8  # Recent messages are important
        )

        try:
            # Get optimized messages for API
            messages = self.conv_manager.get_messages_for_api()

            # Get AI response
            response = self.client.chat(messages)

            # Add AI response to history
            self.conv_manager.add_message(
                role="assistant",
                content=response,
                importance_score=0.7
            )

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
        # Add user message
        self.conv_manager.add_message(
            role="user",
            content=user_input,
            importance_score=0.8
        )

        response_text = ""

        try:
            # Get optimized messages
            messages = self.conv_manager.get_messages_for_api()

            # Stream AI response
            for chunk in self.client.chat_stream(messages):
                response_text += chunk
                yield chunk

            # Add complete response to history
            self.conv_manager.add_message(
                role="assistant",
                content=response_text,
                importance_score=0.7
            )

        except Exception as e:
            error_msg = f"\n\n❌ Error: {str(e)}"
            yield error_msg

    def show_context_stats(self):
        """Display detailed context statistics"""
        stats = self.conv_manager.get_context_stats()

        # Create table
        table = Table(title="📊 Context Statistics", show_header=True)
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="yellow")

        table.add_row("Total Messages", str(stats.total_messages))
        table.add_row("Total Tokens", f"{stats.total_tokens:,}")
        table.add_row("Context Limit", f"{stats.context_limit:,}")
        table.add_row("Tokens Remaining", f"{stats.tokens_remaining:,}")
        table.add_row("Utilization", f"{stats.utilization_percent:.1f}%")
        table.add_row("System Tokens", str(stats.system_tokens))
        table.add_row("User Tokens", str(stats.user_tokens))
        table.add_row("Assistant Tokens", str(stats.assistant_tokens))

        # Add warning if approaching limit
        if stats.utilization_percent > 80:
            table.add_row("⚠️  Warning", "Context approaching limit!", style="bold red")

        self.console.print(table)

    def show_pruning_info(self):
        """Show information about pruning"""
        info = f"""
## 🔧 Context Management

**Current Strategy:** {self.conv_manager.pruning_strategy.value}

**Available Strategies:**
- `sliding_window` - Keep most recent N messages
- `priority_based` - Keep high-importance messages
- `importance_scoring` - Score-based retention
- `semantic_compression` - Remove redundant content

**Auto-pruning:** {'Enabled' if self.conv_manager.needs_pruning() else 'Not needed'}

**Change strategy:** `/strategy <name>`
        """
        self.console.print(Panel(Markdown(info), title="Context Management", border_style="blue"))

    def set_pruning_strategy(self, strategy_name: str):
        """Set pruning strategy"""
        try:
            strategy = PruningStrategy(strategy_name)
            self.conv_manager.pruning_strategy = strategy
            self.console.print(f"[green]✓ Pruning strategy set to: {strategy_name}[/green]")
        except ValueError:
            self.console.print(f"[red]Invalid strategy: {strategy_name}[/red]")
            self.console.print("Available: sliding_window, priority_based, importance_scoring, semantic_compression")

    def clear_history(self):
        """Clear conversation history (keep system prompt)"""
        self.conv_manager.clear_history(keep_system=True)
        self.console.print("[yellow]✓ Conversation history cleared[/yellow]")

    def run(self):
        """Run the interactive chatbot"""
        # Display welcome message
        welcome = """
# 🤖 AI Assistant - Module 2 (Enhanced)

**New Features:**
- 🧠 Advanced context management
- 📊 Real-time token tracking
- ✂️ Intelligent message pruning
- 📈 Context optimization

**Commands:**
- Type your message to chat
- `/stats` - Show detailed context statistics
- `/context` - Show context management info
- `/strategy <name>` - Change pruning strategy
- `/clear` - Clear conversation history
- `/help` - Show this help
- `/quit` or `/exit` - Exit

Let's chat with intelligent context management!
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
                        self.show_context_stats()
                        continue
                    elif user_input == "/context":
                        self.show_pruning_info()
                        continue
                    elif user_input.startswith("/strategy "):
                        strategy = user_input.split(" ", 1)[1]
                        self.set_pruning_strategy(strategy)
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

                # Show context warning if approaching limit
                stats = self.conv_manager.get_context_stats()
                if stats.utilization_percent > 80:
                    self.console.print(
                        f"[yellow]⚠️  Context: {stats.utilization_percent:.1f}% "
                        f"({stats.tokens_remaining:,} tokens remaining)[/yellow]"
                    )

            except KeyboardInterrupt:
                self.console.print("\n\n[yellow]👋 Goodbye![/yellow]")
                break
            except EOFError:
                self.console.print("\n\n[yellow]👋 Goodbye![/yellow]")
                break
            except Exception as e:
                self.console.print(f"\n[red]Error: {e}[/red]")
