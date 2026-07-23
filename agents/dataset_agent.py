from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from .base_agent import BaseAgent
from .state import WorkflowState

class DatasetAgent(BaseAgent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        super().__init__("DatasetAgent", model_name)
        if not self.is_mock:
            self.llm = ChatGoogleGenerativeAI(model=self.model_name)
        
    def invoke(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Mocks fetching a dataset. In reality, this would use sklearn.datasets
        or an API like OpenML/Kaggle.
        """
        if self.is_mock:
            return {"dataset_info": {
                "source": "openml",
                "name": "diabetes",
                "description": "Loaded diabetes dataset from OpenML (Mock Mode)"
            }}
            
        query = state.get("user_query", "")
        
        prompt = f"""
        You are the Dataset Agent. Given the query: '{query}', 
        decide which dataset from OpenML is most appropriate. 
        Common datasets include 'diabetes', 'credit-g', 'bank-marketing', 'adult', 'breast-cancer', 'titanic'.
        Return ONLY the exact string name of the dataset (e.g. 'credit-g').
        """
        
        dataset_name = self.llm.invoke(prompt).content.strip().lower()
        
        dataset_info = {
            "source": "openml",
            "name": dataset_name,
            "description": f"Loaded {dataset_name} from OpenML"
        }
        
        return {"dataset_info": dataset_info}
