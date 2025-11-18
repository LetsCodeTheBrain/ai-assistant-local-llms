#!/usr/bin/env python3
"""
AI Assistant - Enhanced Version (Module 2)
With advanced conversation management and context optimization
"""

import sys
from rich.console import Console
from src.core.config import config
from src.core.client import AIClient
from src.core.ollama_client import OllamaClient
from src.chatbot_v2 import EnhancedChatbot


def main():
    """Main entry point for enhanced chatbot"""
    console = Console()

    # Display banner
    console.print("\n[bold cyan]🤖 AI Assistant - Enterprise System[/bold cyan]")
    console.print("[dim]Module 2: Advanced Context Management[/dim]\n")

    # Validate configuration
    if not config.validate():
        console.print("\n[red]❌ Configuration validation failed![/red]")
        console.print("[yellow]Please check your .env file[/yellow]")
        sys.exit(1)

    # Choose and test AI client
    if config.use_ollama:
        console.print("🔄 Using Ollama (local AI)...")
        console.print(f"   Model: {config.ollama.model}")
        client = OllamaClient(
            base_url=config.ollama.base_url,
            model=config.ollama.model
        )
    else:
        console.print("🔄 Testing OpenAI connection...")
        client = AIClient()

    if not client.validate_connection():
        if config.use_ollama:
            console.print("[red]❌ Could not connect to Ollama[/red]")
            console.print("[yellow]Make sure Ollama is running: ollama serve[/yellow]")
        else:
            console.print("[red]❌ Could not connect to OpenAI API[/red]")
            console.print("[yellow]Please check your API key[/yellow]")
        sys.exit(1)

    console.print("[green]✓ Connected successfully![/green]")
    console.print("[cyan]✓ Context manager initialized[/cyan]\n")

    # Run enhanced chatbot
    try:
        chatbot = EnhancedChatbot(client=client)
        chatbot.run()
    except Exception as e:
        console.print(f"\n[red]Fatal error: {e}[/red]")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
