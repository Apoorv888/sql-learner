import os
import json
import logging
from typing import Any, Dict, Optional, Type
from pydantic import BaseModel
from config import config
from src.ai.prompt_templates import SYSTEM_INSTRUCTION

logger = logging.getLogger("sql_learner.gemini_client")

class GeminiClient:
    """Wrapper for Google GenAI SDK (google-genai)."""

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        self.api_key = api_key if api_key is not None else config.GEMINI_API_KEY
        self.model_name = model or config.GEMINI_MODEL
        self._client = None

        if self.api_key:
            try:
                from google import genai
                self._client = genai.Client(api_key=self.api_key)
                logger.info("Initialized Google GenAI client with model %s", self.model_name)
            except Exception as e:
                logger.warning("Failed to initialize Google GenAI SDK: %s", e)
                self._client = None

    @property
    def is_available(self) -> bool:
        return self._client is not None

    def generate_structured_response(
        self,
        prompt: str,
        response_schema: Type[BaseModel],
        system_instruction: str = SYSTEM_INSTRUCTION
    ) -> Optional[BaseModel]:
        """Calls Gemini with structured JSON output enforcement."""
        if not self.is_available:
            logger.debug("Gemini client not configured or API key missing.")
            return None

        try:
            from google.genai import types
            
            response = self._client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                    temperature=0.2
                )
            )

            if response and response.text:
                # Parse using Pydantic schema
                data = json.loads(response.text)
                return response_schema.model_validate(data)
            return None

        except Exception as e:
            logger.error("Gemini API call failed: %s", e, exc_info=True)
            return None

gemini_client = GeminiClient()
