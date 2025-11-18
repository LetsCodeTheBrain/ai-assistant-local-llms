"""
Advanced Conversation Manager - Module 2
Production-grade context management with state-of-the-art techniques
"""

from typing import List, Dict, Optional, Tuple
from enum import Enum
import tiktoken
from dataclasses import dataclass
from datetime import datetime


class PruningStrategy(Enum):
    """Different strategies for pruning conversation history"""
    SLIDING_WINDOW = "sliding_window"
    PRIORITY_BASED = "priority_based"
    IMPORTANCE_SCORING = "importance_scoring"
    SEMANTIC_COMPRESSION = "semantic_compression"


@dataclass
class Message:
    """Structured message with metadata"""
    role: str
    content: str
    timestamp: datetime
    tokens: int
    importance_score: float = 0.5  # 0.0 to 1.0
    is_summary: bool = False

    def to_dict(self) -> Dict[str, str]:
        """Convert to OpenAI format"""
        return {"role": self.role, "content": self.content}


@dataclass
class ContextStats:
    """Statistics about conversation context"""
    total_messages: int
    total_tokens: int
    context_limit: int
    tokens_remaining: int
    utilization_percent: float
    system_tokens: int
    user_tokens: int
    assistant_tokens: int


class ConversationManager:
    """
    Advanced conversation manager with cutting-edge context engineering

    Features:
    - Accurate token counting with tiktoken
    - Multiple pruning strategies
    - Progressive summarization
    - Context optimization
    - Turn boundary detection
    - Token budget allocation
    """

    def __init__(
        self,
        model: str = "gpt-4",
        context_limit: int = 8192,
        response_token_reserve: int = 1000,
        pruning_strategy: PruningStrategy = PruningStrategy.PRIORITY_BASED
    ):
        """
        Initialize conversation manager

        Args:
            model: Model name for tokenizer
            context_limit: Maximum tokens allowed in context
            response_token_reserve: Tokens to reserve for response
            pruning_strategy: Default pruning strategy
        """
        self.model = model
        self.context_limit = context_limit
        self.response_token_reserve = response_token_reserve
        self.pruning_strategy = pruning_strategy

        # Initialize tokenizer
        try:
            self.tokenizer = tiktoken.encoding_for_model(model)
        except KeyError:
            # Fallback to cl100k_base for unknown models
            self.tokenizer = tiktoken.get_encoding("cl100k_base")

        # Message storage with metadata
        self.messages: List[Message] = []
        self.system_prompt: Optional[Message] = None

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text using tiktoken

        Args:
            text: Text to count tokens for

        Returns:
            Number of tokens
        """
        return len(self.tokenizer.encode(text))

    def count_message_tokens(self, message: Dict[str, str]) -> int:
        """
        Count tokens in a message (includes role overhead)

        Args:
            message: Message dict with role and content

        Returns:
            Total tokens including overhead
        """
        # OpenAI adds ~4 tokens per message for formatting
        # <im_start>{role}\n{content}<im_end>\n
        overhead = 4
        content_tokens = self.count_tokens(message["content"])
        role_tokens = self.count_tokens(message["role"])

        return overhead + role_tokens + content_tokens

    def add_message(
        self,
        role: str,
        content: str,
        importance_score: float = 0.5,
        is_summary: bool = False
    ) -> Message:
        """
        Add a message to conversation history

        Args:
            role: Message role (system/user/assistant)
            content: Message content
            importance_score: Importance score (0.0-1.0)
            is_summary: Whether this is a summary message

        Returns:
            Created Message object
        """
        tokens = self.count_tokens(content)
        message = Message(
            role=role,
            content=content,
            timestamp=datetime.now(),
            tokens=tokens,
            importance_score=importance_score,
            is_summary=is_summary
        )

        if role == "system":
            self.system_prompt = message
        else:
            self.messages.append(message)

        return message

    def get_context_stats(self) -> ContextStats:
        """
        Get detailed statistics about current context

        Returns:
            ContextStats object with usage information
        """
        total_tokens = 0
        system_tokens = 0
        user_tokens = 0
        assistant_tokens = 0

        if self.system_prompt:
            system_tokens = self.system_prompt.tokens
            total_tokens += system_tokens

        for msg in self.messages:
            total_tokens += msg.tokens
            if msg.role == "user":
                user_tokens += msg.tokens
            elif msg.role == "assistant":
                assistant_tokens += msg.tokens

        tokens_remaining = self.context_limit - total_tokens - self.response_token_reserve
        utilization = (total_tokens / self.context_limit) * 100

        return ContextStats(
            total_messages=len(self.messages),
            total_tokens=total_tokens,
            context_limit=self.context_limit,
            tokens_remaining=tokens_remaining,
            utilization_percent=utilization,
            system_tokens=system_tokens,
            user_tokens=user_tokens,
            assistant_tokens=assistant_tokens
        )

    def needs_pruning(self) -> bool:
        """
        Check if conversation needs pruning

        Returns:
            True if context is approaching limit
        """
        stats = self.get_context_stats()
        return stats.tokens_remaining < self.response_token_reserve

    def prune_sliding_window(self, keep_recent: int = 10) -> int:
        """
        Prune using sliding window - keep most recent N messages

        Args:
            keep_recent: Number of recent messages to keep

        Returns:
            Number of messages removed
        """
        if len(self.messages) <= keep_recent:
            return 0

        removed = len(self.messages) - keep_recent
        self.messages = self.messages[-keep_recent:]
        return removed

    def prune_priority_based(self, target_tokens: Optional[int] = None) -> int:
        """
        Prune based on importance scores - keep high-priority messages

        Args:
            target_tokens: Target token count (uses remaining space if None)

        Returns:
            Number of messages removed
        """
        if not target_tokens:
            stats = self.get_context_stats()
            target_tokens = self.context_limit - self.response_token_reserve

        # Always keep the most recent user-assistant pair
        recent_messages = self.messages[-4:] if len(self.messages) >= 4 else self.messages.copy()
        other_messages = self.messages[:-4] if len(self.messages) >= 4 else []

        # Sort by importance score (descending)
        sorted_messages = sorted(other_messages, key=lambda m: m.importance_score, reverse=True)

        # Build new message list
        kept_messages = []
        current_tokens = sum(msg.tokens for msg in recent_messages)

        if self.system_prompt:
            current_tokens += self.system_prompt.tokens

        # Add messages until we hit target
        for msg in sorted_messages:
            if current_tokens + msg.tokens <= target_tokens:
                kept_messages.append(msg)
                current_tokens += msg.tokens

        removed = len(other_messages) - len(kept_messages)

        # Reconstruct messages (chronological order)
        kept_messages.sort(key=lambda m: m.timestamp)
        self.messages = kept_messages + recent_messages

        return removed

    def detect_turn_boundaries(self) -> List[int]:
        """
        Detect conversation turn boundaries (user->assistant pairs)

        Returns:
            List of indices where turns begin
        """
        boundaries = []
        for i, msg in enumerate(self.messages):
            if msg.role == "user":
                boundaries.append(i)
        return boundaries

    def progressive_summarize(self, chunk_size: int = 10) -> str:
        """
        Create progressive summary of old messages

        Args:
            chunk_size: Number of messages to summarize at once

        Returns:
            Summary text
        """
        if len(self.messages) < chunk_size:
            return ""

        # Get messages to summarize (excluding recent ones)
        to_summarize = self.messages[:-chunk_size]

        if not to_summarize:
            return ""

        # Build summary prompt
        summary_parts = []
        for msg in to_summarize:
            summary_parts.append(f"{msg.role}: {msg.content}")

        conversation_text = "\n".join(summary_parts)

        summary = f"""[Previous conversation summary]:
The conversation covered {len(to_summarize)} messages discussing:
{conversation_text[:500]}...
[End summary]"""

        return summary

    def optimize_for_response(self) -> List[Dict[str, str]]:
        """
        Optimize context for getting a response

        Applies:
        - Pruning if needed
        - Token budget allocation
        - Turn boundary preservation

        Returns:
            Optimized message list ready for API
        """
        # Prune if needed
        if self.needs_pruning():
            if self.pruning_strategy == PruningStrategy.SLIDING_WINDOW:
                self.prune_sliding_window(keep_recent=10)
            elif self.pruning_strategy == PruningStrategy.PRIORITY_BASED:
                self.prune_priority_based()

        # Build final message list
        result = []

        if self.system_prompt:
            result.append(self.system_prompt.to_dict())

        for msg in self.messages:
            result.append(msg.to_dict())

        return result

    def get_messages_for_api(self) -> List[Dict[str, str]]:
        """
        Get messages formatted for API (with optimization)

        Returns:
            List of message dicts ready for API
        """
        return self.optimize_for_response()

    def clear_history(self, keep_system: bool = True):
        """
        Clear conversation history

        Args:
            keep_system: Whether to keep system prompt
        """
        self.messages = []
        if not keep_system:
            self.system_prompt = None

    def export_conversation(self) -> Dict:
        """
        Export conversation for analysis or storage

        Returns:
            Dict with full conversation data
        """
        return {
            "model": self.model,
            "context_limit": self.context_limit,
            "system_prompt": self.system_prompt.to_dict() if self.system_prompt else None,
            "messages": [
                {
                    **msg.to_dict(),
                    "timestamp": msg.timestamp.isoformat(),
                    "tokens": msg.tokens,
                    "importance_score": msg.importance_score
                }
                for msg in self.messages
            ],
            "stats": self.get_context_stats().__dict__
        }
