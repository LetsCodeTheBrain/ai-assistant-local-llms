#!/usr/bin/env python3
"""
AI Assistant - Main Entry Point
Module 1: Basic Chatbot with OpenAI
"""

import sys
from rich.console import Console
from src.core.config import config
from src.core.client import AIClient
from src.core.ollama_client import OllamaClient
from src.chatbot import SimpleChatbot


def main():
    """Main entry point"""
    console = Console()

    # Display banner
    console.print("\n[bold cyan]🤖 AI Assistant - Enterprise System[/bold cyan]")
    console.print("[dim]Module 1: Basic Chatbot[/dim]\n")

    # Validate configuration
    if not config.validate():
        console.print("\n[red]❌ Configuration validation failed![/red]")
        console.print("[yellow]Please check your .env file[/yellow]")
        console.print("\n[dim]Tip: Copy .env.example to .env and add your API key[/dim]")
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
            console.print("[yellow]Please check your API key and internet connection[/yellow]")
        sys.exit(1)

    console.print("[green]✓ Connected successfully![/green]\n")

    # Run chatbot
    try:
        chatbot = SimpleChatbot(client=client)
        chatbot.run()
    except Exception as e:
        console.print(f"\n[red]Fatal error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
