"""
Ollama Client Wrapper
Handles local AI model communication via Ollama
"""

import json
from typing import List, Dict, Optional, Generator
import httpx


class OllamaClient:
    """Wrapper for Ollama local AI with OpenAI-compatible interface"""

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2:latest"):
        """
        Initialize Ollama client

        Args:
            base_url: Ollama server URL
            model: Model name to use
        """
        self.base_url = base_url
        self.model = model
        self.max_tokens = 2000
        self.temperature = 0.7

    def chat(
        self,
        messages: List[Dict[str, str]],
        stream: bool = False,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Send chat completion request (OpenAI-compatible interface)

        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream (handled by chat_stream)
            temperature: Sampling temperature
            max_tokens: Maximum tokens in response

        Returns:
            Complete response text
        """
        try:
            # Convert messages to Ollama format
            prompt = self._format_messages(messages)

            response = httpx.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": temperature or self.temperature,
                    "stream": False
                },
                timeout=60.0
            )
            response.raise_for_status()

            result = response.json()
            return result.get("response", "")

        except httpx.HTTPError as e:
            raise RuntimeError(f"Ollama API error: {str(e)}")
        except Exception as e:
            raise RuntimeError(f"Unexpected error: {str(e)}")

    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Generator[str, None, None]:
        """
        Stream chat completion response

        Args:
            messages: List of message dicts
            temperature: Sampling temperature
            max_tokens: Maximum tokens

        Yields:
            Chunks of response text as they arrive
        """
        try:
            # Convert messages to Ollama format
            prompt = self._format_messages(messages)

            with httpx.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "temperature": temperature or self.temperature,
                    "stream": True
                },
                timeout=60.0
            ) as response:
                response.raise_for_status()

                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if "response" in data:
                                yield data["response"]
                        except json.JSONDecodeError:
                            continue

        except httpx.HTTPError as e:
            yield f"\n\n❌ Error: {str(e)}"
        except Exception as e:
            yield f"\n\n❌ Unexpected error: {str(e)}"

    def _format_messages(self, messages: List[Dict[str, str]]) -> str:
        """
        Convert OpenAI-style messages to a single prompt for Ollama

        Args:
            messages: List of message dicts

        Returns:
            Formatted prompt string
        """
        prompt_parts = []

        for msg in messages:
            role = msg["role"]
            content = msg["content"]

            if role == "system":
                prompt_parts.append(f"System: {content}\n")
            elif role == "user":
                prompt_parts.append(f"User: {content}\n")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}\n")

        # Add final prompt for assistant to respond
        prompt_parts.append("Assistant: ")

        return "\n".join(prompt_parts)

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count (rough approximation)
        """
        return len(text) // 4

    def validate_connection(self) -> bool:
        """Test Ollama connection"""
        try:
            response = httpx.get(f"{self.base_url}/api/tags", timeout=5.0)
            response.raise_for_status()
            return True
        except Exception as e:
            print(f"❌ Ollama connection test failed: {e}")
            return False
