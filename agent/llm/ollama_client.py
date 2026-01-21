"""Ollama LLM client for local model inference."""

import httpx
from typing import Optional, Dict, Any
import json

from config import settings


class OllamaClient:
    """Client for interacting with Ollama LLM API.
    
    Provides async interface to local Ollama models for:
    - Text generation
    - Meal plan creation
    - Natural language understanding
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None
    ):
        """Initialize Ollama client.
        
        Args:
            base_url: Ollama API base URL (defaults to config)
            model: Model name to use (defaults to config)
            timeout: Request timeout in seconds (defaults to config)
        """
        self.base_url = base_url or settings.ollama_base_url
        self.model = model or settings.ollama_model
        self.timeout = timeout or settings.ollama_timeout
        
        # Ensure base_url doesn't end with /
        self.base_url = self.base_url.rstrip("/")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text completion using Ollama.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text response
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        endpoint = f"{self.base_url}/api/generate"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        if max_tokens:
            payload["options"]["num_predict"] = max_tokens
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(endpoint, json=payload)
                response.raise_for_status()
                
                result = response.json()
                return result.get("response", "")
                
            except httpx.HTTPError as e:
                # Log error and return fallback
                print(f"Ollama API error: {e}")
                raise
    
    async def chat(
        self,
        messages: list[Dict[str, str]],
        temperature: float = 0.7
    ) -> str:
        """Chat completion using conversation history.
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            
        Returns:
            Generated response
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        endpoint = f"{self.base_url}/api/chat"
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(endpoint, json=payload)
                response.raise_for_status()
                
                result = response.json()
                message = result.get("message", {})
                return message.get("content", "")
                
            except httpx.HTTPError as e:
                print(f"Ollama chat API error: {e}")
                raise
    
    async def check_health(self) -> bool:
        """Check if Ollama service is available.
        
        Returns:
            True if service is healthy, False otherwise
        """
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.get(f"{self.base_url}/api/tags")
                return response.status_code == 200
        except Exception:
            return False
    
    async def list_models(self) -> list[str]:
        """List available models in Ollama.
        
        Returns:
            List of model names
        """
        endpoint = f"{self.base_url}/api/tags"
        
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                response = await client.get(endpoint)
                response.raise_for_status()
                
                result = response.json()
                models = result.get("models", [])
                return [model.get("name", "") for model in models]
        except Exception as e:
            print(f"Error listing models: {e}")
            return []
