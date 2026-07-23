from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from .base_agent import BaseAgent
from .state import WorkflowState

class EvaluationAgent(BaseAgent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        super().__init__("EvaluationAgent", model_name)
        if not self.is_mock:
            self.llm = ChatGoogleGenerativeAI(model=self.model_name)
        
    def invoke(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Appends evaluation code (ROC, Accuracy, SHAP) to the generated_code.
        """
        code = state.get("generated_code", "")
        
        if self.is_mock:
            mock_eval = "print('Mock Mode: Evaluating model...')\n" \
                        "print('Mock Mode: Accuracy is 95%')\n"
            return {"generated_code": code + "\n\n# --- EVALUATION ---\n" + mock_eval}
            
        prompt = f"""
        You are the Evaluation Agent for AutoML-Researcher.
        Here is the machine learning training script generated so far:
        ```python
        {code}
        ```
        Write ONLY the Python code to append to this script to evaluate the model.
        Assume the model is named 'model' or 'clf', and test data is 'X_test', 'y_test'.
        The code should:
        1. Calculate accuracy and a classification report.
        2. Print the metrics clearly to stdout.
        
        Only output the raw Python code to be appended. Do not include markdown formatting like ```python.
        """
        
        response = self.llm.invoke(prompt)
        
        eval_code = response.content.replace("```python", "").replace("```", "").strip()
        
        return {"generated_code": code + "\n\n# --- EVALUATION ---\n" + eval_code}
