from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from .base_agent import BaseAgent
from .state import WorkflowState

class CodingAgent(BaseAgent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        super().__init__("CodingAgent", model_name)
        if not self.is_mock:
            self.llm = ChatGoogleGenerativeAI(model=self.model_name)
        
    def invoke(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Generates Python code for training a model using the provided dataset.
        """
        if self.is_mock:
            mock_code = "print('Mock Mode: Loading diabetes dataset...')\n" \
                        "print('Mock Mode: Imputing and encoding...')\n" \
                        "print('Mock Mode: Training RandomForestClassifier...')\n" \
                        "# In mock mode, we don't actually define X_test or model to avoid real execution overhead\n"
            return {"generated_code": mock_code}
            
        ds_info = state.get("dataset_info", {})
        ds_name = ds_info.get("name", "iris")
        
        prompt = f"""
        You are the Coding Agent for AutoML-Researcher.
        Write a complete, runnable Python script that:
        1. Loads the '{ds_name}' dataset using sklearn.datasets.fetch_openml(name='{ds_name}', as_frame=True).
        2. Handles any missing values (imputation) and encodes categorical variables if necessary.
        3. Splits it into train/test sets.
        4. Trains a RandomForestClassifier.
        
        Important: Ensure variables X_test, y_test, and the model (as 'model') are available in the global scope for the next agent to evaluate.
        Only output the raw Python code. Do not include markdown formatting like ```python.
        """
        
        response = self.llm.invoke(prompt)
        
        code = response.content.replace("```python", "").replace("```", "").strip()
        
        return {"generated_code": code}
