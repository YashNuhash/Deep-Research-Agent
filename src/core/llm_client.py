"""
Together AI & Gemini LLM Client for Deep Research Agent

Provides a unified interface for LLM inference using either Together AI or Google Gemini.
Supports multiple models with automatic fallback and token tracking.
"""

import os
import time
from typing import Optional, List, Dict, Any, Generator
from dataclasses import dataclass
from dotenv import load_dotenv

try:
    from together import Together
except ImportError:
    Together = None



try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

load_dotenv()


@dataclass
class LLMResponse:
    """Structured response from LLM"""
    content: str
    model: str
    usage: Dict[str, int]
    finish_reason: str = "stop"


class LLMClient:
    """
    Unified LLM Client (OpenRouter, Gemini, Together)
    
    Handles all LLM inference for the Deep Research Agent system.
    Supports streaming, token tracking, and model selection.
    """
    
    # Available models
    MODELS = {
        "default": "mistralai/devstral-2512:free",  # Free OpenRouter model
        "fast": "mistralai/devstral-2512:free",
        "reasoning": "mistralai/devstral-2512:free",
        "gemini-flash": "gemini-flash-latest",
        "gemini-pro": "gemini-pro-latest",
    }
    
    
    def __init__(self):
        """Initialize LLM client with auto-discovery of keys."""
        
        self.total_tokens_used = 0
        self.total_cost = 0.0
        self.provider = None
        self.client = None
        
        # Checking for model overrides from env vars (e.g., from Modal secrets)
        default_model = os.getenv("DEFAULT_MODEL", "mistralai/devstral-2512:free")
        fast_model = os.getenv("FAST_MODEL", "mistralai/devstral-2512:free") # Use fast model if available or fallback
        
        self.MODELS["default"] = default_model
        self.MODELS["fast"] = fast_model
        self.MODELS["reasoning"] = default_model  # Default to reasoning with the strong model

        # 1. Try OpenRouter (Preferred)
        self.openrouter_key = os.getenv("OPENROUTER_API_KEY")
        if self.openrouter_key:
            if OpenAI is None:
                raise ImportError("openai package required for OpenRouter. pip install openai")
            
            self.client = OpenAI(
                base_url="https://openrouter.ai/api/v1",
                api_key=self.openrouter_key,
                default_headers={
                    "HTTP-Referer": "https://github.com/YashNuhash/Deep-Research-Agent",
                    "X-Title": "Deep Research Agent"
                }
            )
            self.provider = "openrouter"
            print(f"Using OpenRouter provider with default model: {default_model}")
            return
            
        # 2. Try Together
        self.together_key = os.getenv("TOGETHER_API_KEY")
        if self.together_key and Together:
            self.client = Together(api_key=self.together_key)
            self.provider = "together"
            # Update models for Together if not overridden by env vars with specific OpenRouter names
            if not os.getenv("DEFAULT_MODEL"):
                self.MODELS = {
                    "default": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
                    "fast": "meta-llama/Llama-3.1-8B-Instruct-Turbo",
                    "reasoning": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
                }
            print("Using Together provider")
            return
            
        raise ValueError("No valid API key found. Set OPENROUTER_API_KEY or TOGETHER_API_KEY.")
            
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
        """
        model_name = self.MODELS.get(model, model)
        
        if self.provider == "openrouter":
            return self._chat_openrouter(messages, model_name, temperature, max_tokens, system_prompt)
        elif self.provider == "together":
            return self._chat_together(messages, model_name, temperature, max_tokens, system_prompt)

    def _chat_openrouter(self, messages, model_name, temperature, max_tokens, system_prompt) -> LLMResponse:
        # Prepend system prompt if provided
        if system_prompt:
             if messages[0]['role'] != 'system':
                messages = [{"role": "system", "content": system_prompt}] + messages
        
        try:
            response = self.client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            
            content = response.choices[0].message.content
            usage = {
                "prompt_tokens": response.usage.prompt_tokens,
                "completion_tokens": response.usage.completion_tokens,
                "total_tokens": response.usage.total_tokens,
            }
            self.total_tokens_used += usage["total_tokens"]
            
            return LLMResponse(
                content=content,
                model=model_name,
                usage=usage,
                finish_reason=response.choices[0].finish_reason
            )
        except Exception as e:
            raise Exception(f"OpenRouter API Error: {str(e)}")

    def _chat_together(self, messages, model_name, temperature, max_tokens, system_prompt) -> LLMResponse:
        # Prepend system prompt if provided
        if system_prompt:
             # Check if system message already exists
             if messages[0]['role'] != 'system':
                messages = [{"role": "system", "content": system_prompt}] + messages
        
        response = self.client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        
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
        """Stream a chat completion response."""
        model_name = self.MODELS.get(model, model)
        
        # Common OpenAI/OpenRouter/Together streaming logic
        if self.provider in ["openrouter", "together"]:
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
        """Simple single-turn query."""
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
    """Quick utility function for single LLM queries."""
    client = LLMClient()
    return client.simple_query(query, model=model, system_prompt=system_prompt)
