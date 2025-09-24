"""
Gemini API Client for RAG Service
Replaces OpenAI with Google's Gemini API for LLM functionality
"""

import os
import google.generativeai as genai
from typing import Optional, Dict, Any
import logging

logger = logging.getLogger(__name__)

class GeminiClient:
    """
    Wrapper for Google Gemini API to replace OpenAI ChatGPT
    """
    
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-1.5-flash"):
        """
        Initialize Gemini client
        
        Args:
            api_key: Gemini API key (defaults to GEMINI_API_KEY env var)
            model_name: Gemini model to use (gemini-1.5-flash, gemini-1.5-pro, etc.)
        """
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY environment variable or api_key parameter required")
        
        self.model_name = model_name
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model_name)
        
        # Generation config for consistent behavior
        self.generation_config = {
            "temperature": 0.1,
            "top_p": 0.8,
            "top_k": 40,
            "max_output_tokens": 8192,
        }
    
    def generate_response(self, prompt: str, temperature: float = 0.1, max_tokens: int = 8192) -> str:
        """
        Generate response using Gemini API
        
        Args:
            prompt: Input prompt/question
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens in response
            
        Returns:
            Generated text response
        """
        try:
            # Update generation config with provided parameters
            config = self.generation_config.copy()
            config["temperature"] = temperature
            config["max_output_tokens"] = max_tokens
            
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(**config)
            )
            
            if response.candidates and response.candidates[0].content:
                return response.candidates[0].content.parts[0].text
            else:
                logger.warning("Empty response from Gemini API")
                return "I apologize, but I couldn't generate a response. Please try again."
                
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise Exception(f"Failed to generate response: {str(e)}")
    
    def chat_with_context(self, messages: list, temperature: float = 0.1) -> str:
        """
        Chat with conversation context (similar to OpenAI chat completions)
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            
        Returns:
            Generated response text
        """
        try:
            # Convert messages to a single prompt for Gemini
            prompt_parts = []
            for msg in messages:
                role = msg.get('role', 'user')
                content = msg.get('content', '')
                
                if role == 'system':
                    prompt_parts.append(f"System: {content}")
                elif role == 'user':
                    prompt_parts.append(f"Human: {content}")
                elif role == 'assistant':
                    prompt_parts.append(f"Assistant: {content}")
            
            full_prompt = "\n\n".join(prompt_parts)
            return self.generate_response(full_prompt, temperature)
            
        except Exception as e:
            logger.error(f"Gemini chat error: {str(e)}")
            raise Exception(f"Failed to process chat: {str(e)}")

# Factory function for easy integration
def create_gemini_client(model_name: str = "gemini-1.5-flash") -> GeminiClient:
    """
    Factory function to create Gemini client
    
    Args:
        model_name: Gemini model to use
        
    Returns:
        Configured GeminiClient instance
    """
    return GeminiClient(model_name=model_name)

# LangChain-compatible wrapper
class GeminiLLM:
    """
    LangChain-compatible wrapper for Gemini API
    Can be used as a drop-in replacement for ChatOpenAI
    """
    
    def __init__(self, model: str = "gemini-1.5-flash", temperature: float = 0.1, **kwargs):
        self.client = GeminiClient(model_name=model)
        self.temperature = temperature
        self.model = model
    
    def invoke(self, prompt: str) -> str:
        """LangChain invoke method"""
        return self.client.generate_response(prompt, temperature=self.temperature)
    
    def __call__(self, prompt: str) -> str:
        """Direct call method"""
        return self.invoke(prompt)
    
    @property
    def _llm_type(self) -> str:
        return "gemini"
