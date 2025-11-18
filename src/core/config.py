"""
Configuration Management
Handles environment variables and application settings
"""

import os
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class OpenAIConfig(BaseModel):
    """OpenAI API Configuration"""
    api_key: str = Field(..., description="OpenAI API key")
    model: str = Field(default="gpt-4o-mini", description="Model to use")
    max_tokens: int = Field(default=2000, description="Maximum tokens in response")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")

    class Config:
        frozen = True  # Make immutable


class AppConfig(BaseModel):
    """Application Configuration"""
    env: str = Field(default="development", description="Environment (development/production)")
    log_level: str = Field(default="INFO", description="Logging level")

    class Config:
        frozen = True


class OllamaConfig(BaseModel):
    """Ollama Configuration"""
    base_url: str = Field(default="http://localhost:11434", description="Ollama server URL")
    model: str = Field(default="qwen2:latest", description="Model to use")
    max_tokens: int = Field(default=2000, description="Maximum tokens in response")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0, description="Sampling temperature")

    class Config:
        frozen = True


class Config:
    """Central configuration manager"""

    def __init__(self):
        # Determine which AI provider to use
        self.use_ollama = self._get_env("USE_OLLAMA", "true").lower() == "true"

        if self.use_ollama:
            self.ollama = OllamaConfig(
                base_url=self._get_env("OLLAMA_BASE_URL", "http://localhost:11434"),
                model=self._get_env("OLLAMA_MODEL", "qwen2:latest"),
                max_tokens=int(self._get_env("OLLAMA_MAX_TOKENS", "2000")),
                temperature=float(self._get_env("OLLAMA_TEMPERATURE", "0.7"))
            )
        else:
            self.openai = OpenAIConfig(
                api_key=self._get_env("OPENAI_API_KEY"),
                model=self._get_env("OPENAI_MODEL", "gpt-4o-mini"),
                max_tokens=int(self._get_env("OPENAI_MAX_TOKENS", "2000")),
                temperature=float(self._get_env("OPENAI_TEMPERATURE", "0.7"))
            )

        self.app = AppConfig(
            env=self._get_env("APP_ENV", "development"),
            log_level=self._get_env("LOG_LEVEL", "INFO")
        )

    @staticmethod
    def _get_env(key: str, default: Optional[str] = None) -> str:
        """Get environment variable with optional default"""
        value = os.getenv(key, default)
        if value is None:
            raise ValueError(f"Environment variable {key} is required but not set")
        return value

    def validate(self) -> bool:
        """Validate configuration"""
        try:
            if not self.use_ollama:
                # Check API key is not placeholder
                if self.openai.api_key == "your_api_key_here":
                    raise ValueError("Please set a valid OPENAI_API_KEY in your .env file")
            return True
        except Exception as e:
            print(f"❌ Configuration error: {e}")
            return False


# Global config instance
config = Config()
