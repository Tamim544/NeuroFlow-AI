from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from .base_agent import BaseAgent
from .state import WorkflowState

class PlanningAgent(BaseAgent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        super().__init__("PlanningAgent", model_name)
        if not self.is_mock:
            self.llm = ChatGoogleGenerativeAI(model=self.model_name)
        
    def invoke(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Takes the user query and generates a step-by-step plan.
        """
        if self.is_mock:
            return {"plan": [
                "1. Search OpenML for relevant datasets.",
                "2. Preprocess data and split into train/test sets.",
                "3. Train a Random Forest model.",
                "4. Evaluate using accuracy and SHAP values."
            ]}
            
        query = state.get("user_query", "")
        
        prompt = f"""
        You are the Planning Agent for NeuroFlow AI (AutoML-Researcher).
        Your job is to take the user's research query and output a simple, 
        bulleted plan for an ML pipeline.
        
        User Query: {query}
        
        Output only the plan as a Python list of strings (e.g. ["Download dataset", "Preprocess", "Train model"]).
        Do not include markdown blocks, just the list representation.
        """
        
        response = self.llm.invoke(prompt)
        
        try:
            # Safely evaluate the string to a list (in a real app, use structured output/JSON)
            import ast
            plan = ast.literal_eval(response.content.strip("```python\n").strip("```").strip())
            if not isinstance(plan, list):
                plan = [response.content]
        except Exception:
            plan = [response.content]
            
        return {"plan": plan}
