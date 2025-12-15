"""
Together AI & Gemini LLM Client for Deep Research Agent

Provides a unified interface for LLM inference using either Together AI or Google Gemini.
Supports multiple models with automatic fallback and token tracking.
"""

import os
import time
import requests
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
    
    V2 Enhancement: Adaptive model routing based on task type and budget.
    """
    
    # Available models
    # USER STRICT REQUIREMENT: USE ONLY gemma-3-27b-it
    MODELS = {
        "default": "gemma-3-27b-it",
        "fast": "gemma-3-27b-it",
        "reasoning": "gemma-3-27b-it",
        "gemini-flash": "gemma-3-27b-it",
        "gemini-pro": "gemma-3-27b-it",
    }
    
    # V2: Model tiers for adaptive routing
    # All tiers map to gemma-3-27b-it per user request
    MODEL_TIERS = {
        "small": ["gemma-3-27b-it"],
        "medium": ["gemma-3-27b-it"],
        "large": ["gemma-3-27b-it"],
    }
    
    # V2: Task type to model tier mapping
    # All tasks will eventually route to the single available model in the tiers
    TASK_ROUTING = {
        "sanitize": "small",
        "claim_extract": "small",
        "search_format": "small",
        "validate": "medium",
        "citation_parse": "medium",
        "reflexion": "medium",
        "decomposition": "medium",
        "synthesize": "large",
        "final_report": "large",
    }
    
    
    def __init__(self):
        """Initialize LLM client with auto-discovery of keys."""
        
        self.total_tokens_used = 0
        self.total_cost = 0.0
        self.provider = None
        self.client = None
        
        # V2: Budget tracking per task
        self._task_budgets: Dict[str, int] = {}  # task_id -> remaining_budget_ms
        self._task_token_usage: Dict[str, int] = {}  # task_id -> tokens used
        
        # Checking for model overrides from env vars (e.g., from Modal secrets)
        default_model = os.getenv("DEFAULT_MODEL", "gemma-3-27b-it")
        fast_model = os.getenv("FAST_MODEL", "gemma-3-27b-it") # Use fast model if available or fallback
        
        self.MODELS["default"] = default_model
        self.MODELS["fast"] = fast_model
        self.MODELS["reasoning"] = default_model  # Default to reasoning with the strong model

        # 0. Try Google Gemini (Preferred per user request)
        self.google_key = os.getenv("GEMINI_API_KEY")
        if self.google_key:
            self.provider = "google"
            self.MODELS["default"] = "gemma-3-27b-it"
            print(f"Using Google Gemini provider with key: {self.google_key[:10]}...")
            return

        # 1. Try OpenRouter (Secondary)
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
            
        raise ValueError("No valid API key found. Set GEMINI_API_KEY, OPENROUTER_API_KEY or TOGETHER_API_KEY.")
            
    def chat(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 8192,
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
        elif self.provider == "google":
            return self._chat_google(messages, model_name, temperature, max_tokens, system_prompt)
        raise ValueError(f"Unknown provider: {self.provider}")
    
    def _chat_openrouter(self, messages, model_name, temperature, max_tokens, system_prompt) -> LLMResponse:
        """Execute chat via OpenRouter."""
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
        """Execute chat via Together AI."""
        if system_prompt:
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
    
    def _chat_google(self, messages, model_name, temperature, max_tokens, system_prompt) -> LLMResponse:
        """Execute chat via Google Gemini REST API."""
        # STRICT ENFORCEMENT: Always use gemma-3-27b-it if user didn't explicitly ask for something else
        # Even if they did, per user instruction we prioritize gemma-3-27b-it for now, or at least fallback to it.
        
        # We'll just force the model name if it's one of our internal keys or aliases
        # If it's a raw google model name passed by other means, we might respect it, but 
        # given the aggressive 429s and user request, we default aggressively.
        
        if "gemma" not in model_name:
             model_name = "gemma-3-27b-it"
        elif "gemma-3-27b" in model_name and "it" not in model_name:
             model_name = "gemma-3-27b-it"

        # Ensure no double prefix
        msg_model = model_name.replace("models/", "")
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{msg_model}:generateContent?key={self.google_key}"
        
        # Prepare contents
        contents = []
        system_instruction_supported = "gemini" in model_name and "flash" in model_name # Only Gemini Flash/Pro robustly support it via API field
        
        # If model doesn't support systemInstruction (like Gemma), we prepend it
        effective_system_prompt = system_prompt if system_instruction_supported else None
        prepend_system_prompt = system_prompt if not system_instruction_supported else None

        for i, msg in enumerate(messages):
            role = "user" if msg["role"] == "user" else "model"
            if msg["role"] == "system":
                continue
                
            text = msg["content"]
            
            # Prepend system prompt to the first user message if needed
            if prepend_system_prompt and role == "user":
                text = f"{prepend_system_prompt}\n\n{text}"
                prepend_system_prompt = None # Only prepend once
                
            contents.append({
                "role": role,
                "parts": [{"text": text}]
            })
            
        # Handle case where system prompt remains but no user message found (edge case)
        if prepend_system_prompt:
             contents.insert(0, {
                 "role": "user",
                 "parts": [{"text": prepend_system_prompt}]
             })
            
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            }
        }
        
        if effective_system_prompt:
             payload["systemInstruction"] = {
                 "parts": [{"text": effective_system_prompt}]
             }
        
        try:
            response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
            response.raise_for_status()
            data = response.json()
            
            # Parse response
            # Candidates -> content -> parts -> text
            try:
                content = data["candidates"][0]["content"]["parts"][0]["text"]
                finish_reason = data["candidates"][0].get("finishReason", "stop")
                
                usage_meta = data.get("usageMetadata", {})
                usage = {
                    "prompt_tokens": usage_meta.get("promptTokenCount", 0),
                    "completion_tokens": usage_meta.get("candidatesTokenCount", 0),
                    "total_tokens": usage_meta.get("totalTokenCount", 0),
                }
                self.total_tokens_used += usage["total_tokens"]
                
                return LLMResponse(
                    content=content,
                    model=model_name,
                    usage=usage,
                    finish_reason=finish_reason,
                )
            except (KeyError, IndexError) as e:
                # Handle cases where safety blocks content
                if "candidates" in data and not data["candidates"][0].get("content"):
                    finish_reason = data["candidates"][0].get("finishReason", "unknown")
                    raise Exception(f"Gemini blocked content. Reason: {finish_reason}")
                raise Exception(f"Failed to parse Gemini response: {data}")
                
        except Exception as e:
            error_msg = str(e)
            if hasattr(e, 'response') and e.response is not None:
                try:
                    error_msg += f". Details: {e.response.text}"
                except:
                    pass
            raise Exception(f"Gemini API Error: {error_msg}")
    
    # V2: Adaptive Model Routing
    def route_model(
        self,
        task_type: str,
        model_hint: str = "medium",
        budget_remaining_ms: Optional[int] = None,
    ) -> str:
        """
        V2: Select model based on task type, hint, and budget.
        
        Args:
            task_type: Type of task (sanitize, validate, synthesize, etc.)
            model_hint: Hint from task graph (small, medium, large)
            budget_remaining_ms: Optional time budget remaining
            
        Returns:
            Model name to use
        """
        # Determine tier from task type or hint
        tier = self.TASK_ROUTING.get(task_type, model_hint)
        
        # Downgrade if budget is tight
        if budget_remaining_ms is not None and budget_remaining_ms < 2000:
            if tier == "large":
                tier = "medium"
            elif tier == "medium":
                tier = "small"
        
        # Get available models for tier
        models = self.MODEL_TIERS.get(tier, self.MODEL_TIERS["medium"])
        
        # Return first available model in tier
        # Could be enhanced with load balancing, cost optimization
        return models[0] if models else self.MODELS["default"]
    
    def chat_with_routing(
        self,
        messages: List[Dict[str, str]],
        task_type: str = "default",
        model_hint: str = "medium",
        task_id: Optional[str] = None,
        budget_ms: Optional[int] = None,
        temperature: float = 0.7,
        max_tokens: int = 8192,
        system_prompt: Optional[str] = None,
    ) -> LLMResponse:
        """
        V2: Chat with automatic model routing.
        
        Args:
            messages: Chat messages
            task_type: Type of task for routing
            model_hint: Model tier hint
            task_id: Optional task ID for budget tracking
            budget_ms: Optional time budget
            temperature: LLM temperature
            max_tokens: Max tokens
            system_prompt: Optional system prompt
            
        Returns:
            LLMResponse
        """
        # Get remaining budget for task
        remaining = self._task_budgets.get(task_id, budget_ms)
        
        # Route to appropriate model
        model = self.route_model(task_type, model_hint, remaining)
        
        # Execute chat
        start_time = time.time()
        response = self.chat(
            messages=messages,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            system_prompt=system_prompt,
        )
        elapsed_ms = int((time.time() - start_time) * 1000)
        
        # Update budget tracking
        if task_id:
            current = self._task_budgets.get(task_id, budget_ms or 60000)
            self._task_budgets[task_id] = max(0, current - elapsed_ms)
            self._task_token_usage[task_id] = (
                self._task_token_usage.get(task_id, 0) + response.usage.get("total_tokens", 0)
            )
        
        return response
    
    def set_task_budget(self, task_id: str, budget_ms: int) -> None:
        """V2: Set budget for a task."""
        self._task_budgets[task_id] = budget_ms
    
    def get_task_usage(self, task_id: str) -> Dict[str, Any]:
        """V2: Get usage stats for a task."""
        return {
            "budget_remaining_ms": self._task_budgets.get(task_id, 0),
            "tokens_used": self._task_token_usage.get(task_id, 0),
        }
    
    def chat_stream(
        self,
        messages: List[Dict[str, str]],
        model: str = "default",
        temperature: float = 0.7,
        max_tokens: int = 8192,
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

        elif self.provider == "google":
            # Simple non-streaming fallback for now
            response = self._chat_google(messages, model_name, temperature, max_tokens, system_prompt)
            yield response.content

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
