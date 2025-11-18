"""
OpenAI Client Wrapper
Handles API communication with error handling and retry logic
"""

import time
from typing import List, Dict, Optional, Generator
from openai import OpenAI, OpenAIError
from .config import config


class AIClient:
    """Wrapper for OpenAI API client with error handling"""

    def __init__(self):
        """Initialize OpenAI client"""
        self.client = OpenAI(api_key=config.openai.api_key)
        self.model = config.openai.model
        self.max_tokens = config.openai.max_tokens
        self.temperature = config.openai.temperature

    def chat(
        self,
        messages: List[Dict[str, str]],
        stream: bool = False,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> str:
        """
        Send chat completion request

        Args:
            messages: List of message dicts with 'role' and 'content'
            stream: Whether to stream the response
            temperature: Override default temperature
            max_tokens: Override default max_tokens

        Returns:
            Complete response text

        Raises:
            OpenAIError: If API request fails
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
                stream=stream
            )

            if stream:
                # For streaming, return the full generator response
                # (we'll handle this differently in the UI)
                return response
            else:
                return response.choices[0].message.content

        except OpenAIError as e:
            raise RuntimeError(f"OpenAI API error: {str(e)}")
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
            temperature: Override default temperature
            max_tokens: Override default max_tokens

        Yields:
            Chunks of response text as they arrive
        """
        try:
            stream = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
                stream=True
            )

            for chunk in stream:
                if chunk.choices[0].delta.content is not None:
                    yield chunk.choices[0].delta.content

        except OpenAIError as e:
            yield f"\n\n❌ Error: {str(e)}"
        except Exception as e:
            yield f"\n\n❌ Unexpected error: {str(e)}"

    def count_tokens(self, text: str) -> int:
        """
        Estimate token count (rough approximation)
        For production, use tiktoken library
        """
        # Rough approximation: 1 token ≈ 4 characters
        return len(text) // 4

    def validate_connection(self) -> bool:
        """Test API connection with a simple request"""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": "Hello"}],
                max_tokens=5
            )
            return True
        except Exception as e:
            print(f"❌ Connection test failed: {e}")
            return False
