import logging
import asyncio
from typing import Any
from pydantic import PrivateAttr
from google.adk import Agent
from ..services.ai import get_gemini_response

class BaseAgent(Agent):
    """
    Base class for all Agents in The Helm using Google Vertex AI.
    """
    _logger: logging.Logger = PrivateAttr()
    system_prompt: str = ""

    def __init__(self, name: str, model: Any = None, system_prompt: str = ""):
        super().__init__(name=name, model=model or "")
        self._logger = logging.getLogger(f"agent.{name.lower()}")
        if system_prompt:
            self.system_prompt = system_prompt

    async def run(self, input_parts: Any, history: list, extra_function_declarations: list = None) -> str:
        """
        Executes the agent logic using the configured system prompt.
        input_parts can be a string or a list of Part objects.
        """
        # Offload synchronous Vertex AI call to a thread to avoid blocking the event loop
        loop = asyncio.get_running_loop()
        from functools import partial
        
        response = await loop.run_in_executor(
            None, 
            partial(
                get_gemini_response,
                input_parts=input_parts, 
                history=history, 
                system_instruction=self.system_prompt,
                extra_function_declarations=extra_function_declarations
            )
        )
        return response
