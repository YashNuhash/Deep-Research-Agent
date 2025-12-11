"""
Together AI LLM Client for Deep Research Agent

Provides a unified interface for LLM inference using Together AI's API.
Supports multiple models with automatic fallback and token tracking.
"""

import os
from typing import Optional, List, Dict, Any, Generator
from dataclasses import dataclass
from dotenv import load_dotenv

try:
    from together import Together
except ImportError:
    Together = None

load_dotenv()


@dataclass
class LLMResponse:
    """Structured response from LLM"""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str


class LLMClient:
    """
    Together AI LLM Client
    
    Handles all LLM inference for the Deep Research Agent system.
    Supports streaming, token tracking, and model selection.
    """
    
    # Available models on Together AI
    MODELS = {
        "default": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
        "fast": "meta-llama/Llama-3.1-8B-Instruct-Turbo",
        "reasoning": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
        "mixtral": "mistralai/Mixtral-8x7B-Instruct-v0.1",
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM client.
        
        Args:
            api_key: Together AI API key. If not provided, reads from TOGETHER_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("TOGETHER_API_KEY")
        
        if not self.api_key:
            raise ValueError(
                "Together AI API key not found. "
                "Set TOGETHER_API_KEY environment variable or pass api_key parameter."
            )
        
        if Together is None:
            raise ImportError(
                "together package not installed. "
                "Install with: pip install together"
            )
        
        self.client = Together(api_key=self.api_key)
        self.total_tokens_used = 0
        self.total_cost = 0.0
    
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None,
    ) -> LLMResponse:
        """
        Send a chat completion request.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            model: Model identifier (default, fast, reasoning, or full model name)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            system_prompt: Optional system prompt to prepend
            
        Returns:
            LLMResponse with content and metadata
        """
        # Resolve model name
        model_name = self.MODELS.get(model, model)
        
        # Prepend system prompt if provided
        if system_prompt:
            messages = [{"role": "system", "content": system_prompt}] + messages
        
        response = self.client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
        # Track usage
        usage = {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens,
        }
        self.total_tokens_used += usage["total_tokens"]
        
        return LLMResponse(
            content=response.choices[0].message.content,
            model=model_name,
            usage=usage,
            finish_reason=response.choices[0].finish_reason,
        )
    
    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        system_prompt: Optional[str] = None,
    ) -> Generator[str, None, None]:
        """
        Stream a chat completion response.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            model: Model identifier
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
            system_prompt: Optional system prompt to prepend
            
        Yields:
            Content chunks as they arrive
        """
        # Resolve model name
        model_name = self.MODELS.get(model, model)
        
        # Prepend system prompt if provided
        if system_prompt:
            messages = [{"role": "system", "content": system_prompt}] + messages
        
        response = self.client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )
        
        for chunk in response:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def simple_query(
        self,
        query: str,
        model: str = "default",
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        Simple single-turn query.
        
        Args:
            query: User query string
            model: Model identifier
            system_prompt: Optional system prompt
            
        Returns:
            Response content string
        """
        messages = [{"role": "user", "content": query}]
        response = self.chat(messages, model=model, system_prompt=system_prompt)
        return response.content
    
    def get_usage_stats(self) -> Dict[str, Any]:
        """Get current usage statistics."""
        return {
            "total_tokens": self.total_tokens_used,
            "estimated_cost_usd": self.total_cost,
        }


# Convenience function for quick queries
def query_llm(
    query: str,
    model: str = "default",
    system_prompt: Optional[str] = None,
) -> str:
    """
    Quick utility function for single LLM queries.
    
    Args:
        query: User query string
        model: Model identifier
        system_prompt: Optional system prompt
        
    Returns:
        Response content string
    """
    client = LLMClient()
    return client.simple_query(query, model=model, system_prompt=system_prompt)
