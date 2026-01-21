"""Pollinations.ai LLM client for cloud-based inference."""

import httpx
from typing import Optional
import json

from config import settings


class GeminiClient:
    """Client for interacting with Pollinations.ai API (accessing Gemini and other models).
    
    Provides async interface to AI models through Pollinations.ai for:
    - Text generation
    - Meal plan creation
    - Natural language understanding
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        timeout: Optional[int] = None
    ):
        """Initialize Pollinations client.
        
        Args:
            api_key: Pollinations API key
            model: Model name to use (e.g., gemini)
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or settings.gemini_api_key
        self.model = model or settings.gemini_model
        self.timeout = timeout or settings.gemini_timeout
        self.base_url = "https://text.pollinations.ai"
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text completion using Pollinations.ai.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt for context
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated text response
            
        Raises:
            httpx.HTTPError: If API request fails
        """
        # Pollinations.ai uses OpenAI-compatible format
        messages = []
        
        if system_prompt:
            messages.append({
                "role": "system",
                "content": system_prompt
            })
        
        messages.append({
            "role": "user",
            "content": prompt
        })
        
        payload = {
            "messages": messages,
            "model": self.model,
            "temperature": temperature,
            "stream": False
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    self.base_url, 
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                # Try to parse as JSON first
                try:
                    data = response.json()
                    
                    # Extract text from OpenAI-compatible response
                    if isinstance(data, str):
                        # Simple text response
                        return data.strip()
                    elif "choices" in data and len(data["choices"]) > 0:
                        # OpenAI-style response
                        choice = data["choices"][0]
                        if "message" in choice and "content" in choice["message"]:
                            return choice["message"]["content"].strip()
                        elif "text" in choice:
                            return choice["text"].strip()
                except json.JSONDecodeError:
                    # Response is plain text
                    return response.text.strip()
                
                return ""
                
            except httpx.HTTPError as e:
                print(f"Pollinations API error: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Response: {e.response.text}")
                raise
    
    async def chat(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate chat response using conversation history.
        
        Args:
            messages: List of message dicts with 'role' and 'content' keys
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            Generated response text
        """
        payload = {
            "messages": messages,
            "model": self.model,
            "temperature": temperature,
            "stream": False
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                response = await client.post(
                    self.base_url,
                    json=payload,
                    headers=headers
                )
                response.raise_for_status()
                
                data = response.json()
                
                # Extract text from OpenAI-compatible response
                if isinstance(data, str):
                    return data.strip()
                elif "choices" in data and len(data["choices"]) > 0:
                    choice = data["choices"][0]
                    if "message" in choice and "content" in choice["message"]:
                        return choice["message"]["content"].strip()
                    elif "text" in choice:
                        return choice["text"].strip()
                
                return ""
                
            except httpx.HTTPError as e:
                print(f"Pollinations chat API error: {e}")
                if hasattr(e, 'response') and e.response is not None:
                    print(f"Response: {e.response.text}")
                raise
    
    async def check_health(self) -> bool:
        """Check if Pollinations API is accessible.
        
        Returns:
            True if service is healthy, False otherwise
        """
        try:
            # Simple test with minimal prompt
            response = await self.generate("Hello", max_tokens=10)
            return bool(response)
        except Exception as e:
            print(f"Pollinations health check failed: {e}")
            return False
    
    async def list_models(self) -> list[str]:
        """List available models.
        
        Returns:
            List with current model name
        """
        return [self.model]
