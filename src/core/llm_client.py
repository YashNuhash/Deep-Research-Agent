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
    import google.generativeai as genai
except ImportError:
    genai = None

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
    Unified LLM Client (Gemini & Together AI)
    
    Handles all LLM inference for the Deep Research Agent system.
    Supports streaming, token tracking, and model selection.
    """
    
    # Available models
    MODELS = {
        "default": "gemini-flash-latest",
        "fast": "gemini-flash-latest", 
        "reasoning": "gemini-pro-latest", 
        "sota": "gemini-pro-latest",
    }
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the LLM client.
        
        Args:
            api_key: API key. If not provided, reads from environment variables.
        """
        self.provider = "gemini"  # Defaulting to Gemini as requested
        self.client = None
        self.total_tokens_used = 0
        self.total_cost = 0.0

        # Try initializing Gemini
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if self.api_key and genai:
            genai.configure(api_key=self.api_key)
            self.provider = "gemini"
        elif Together and os.getenv("TOGETHER_API_KEY"):
             # Fallback to Together if configured and Gemini is missing
             self.api_key = os.getenv("TOGETHER_API_KEY")
             self.client = Together(api_key=self.api_key)
             self.provider = "together"
             self.MODELS = {
                "default": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
                "fast": "meta-llama/Llama-3.1-8B-Instruct-Turbo",
                "reasoning": "meta-llama/Llama-3.1-70B-Instruct-Turbo",
             }
        else:
             raise ValueError(
                "No valid LLM configuration found. Set GEMINI_API_KEY or TOGETHER_API_KEY."
            )
            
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
        
        if self.provider == "gemini":
            return self._chat_gemini(messages, model_name, temperature, max_tokens, system_prompt)
        else:
            return self._chat_together(messages, model_name, temperature, max_tokens, system_prompt)

    def _chat_gemini(
        self,
        messages: List[Dict[str, str]],
        model_name: str,
        temperature: float,
        max_tokens: int,
        system_prompt: Optional[str] = None,
    ) -> LLMResponse:
        
        # Configure model
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )
        
        # Extract system prompt if not provided specifically but exists in messages
        if not system_prompt and messages[0]['role'] == 'system':
            system_prompt = messages.pop(0)['content']

        model = genai.GenerativeModel(model_name, system_instruction=system_prompt)
        
        # user messages conversion
        chat_history = []
        last_user_message = ""
        
        for msg in messages:
            role = "user" if msg["role"] in ["user", "system"] else "model"
            content = msg["content"]
            if role == "user":
                last_user_message = content
            else:
                chat_history.append({"role": role, "parts": [content]})
        
        # Use simple generation for single turn or chat for history
        try:
            if not chat_history:
                 response = model.generate_content(
                    last_user_message, 
                    generation_config=generation_config
                )
            else:
                chat = model.start_chat(history=chat_history)
                response = chat.send_message(
                    last_user_message,
                    generation_config=generation_config
                )
                
            content = response.text
            
            # Estimate tokens (Gemini doesn't always return usage in the simplified object)
            # using char count / 4 as rough heuristic if not available
            input_tokens = len(last_user_message) // 4
            output_tokens = len(content) // 4
            total_tokens = input_tokens + output_tokens
            
            if hasattr(response, 'usage_metadata'):
                total_tokens = response.usage_metadata.total_token_count

            self.total_tokens_used += total_tokens
            
            return LLMResponse(
                content=content,
                model=model_name,
                usage={"total_tokens": total_tokens},
                finish_reason="stop"
            )
            
        except Exception as e:
            # Simple retry logic for rate limits
             if "429" in str(e):
                 time.sleep(2)
                 return self._chat_gemini(messages, model_name, temperature, max_tokens, system_prompt)
             raise e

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
        
        if self.provider == "gemini":
             # Extract system prompt
            if not system_prompt and messages[0]['role'] == 'system':
                system_prompt = messages.pop(0)['content']

            model = genai.GenerativeModel(model_name, system_instruction=system_prompt)
            last_message = messages[-1]['content']
            
            response = model.generate_content(last_message, stream=True)
            for chunk in response:
                if chunk.text:
                    yield chunk.text
        else:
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
