import os
from typing import Any, Dict, List
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

class BaseAgent:
    """Base class for all agents in the NeuroFlow AI system."""
    def __init__(self, name: str, model_name: str = "gpt-4o-mini"):
        self.name = name
        self.model_name = model_name
        self.api_key = os.getenv("GOOGLE_API_KEY", "")
        self.is_mock = not self.api_key or self.api_key == "mock" or self.api_key == "your-gemini-key-here"
        
    def invoke(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main execution method for the agent.
        Takes the current graph state and returns an updated state.
        """
        raise NotImplementedError("Each agent must implement the invoke method.")
