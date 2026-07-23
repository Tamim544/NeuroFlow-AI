from typing import Dict, Any
from langchain_google_genai import ChatGoogleGenerativeAI
from .base_agent import BaseAgent
from .state import WorkflowState

class WriterAgent(BaseAgent):
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        super().__init__("WriterAgent", model_name)
        if not self.is_mock:
            self.llm = ChatGoogleGenerativeAI(model=self.model_name)
        
    def invoke(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Takes all the context (query, dataset, execution results) and writes a Markdown report.
        """
        if self.is_mock:
            return {"report": "# Mock Research Report\n\n## Abstract\nThis is a mock report generated because no valid Google API Key was provided.\n\n## Results\nThe system successfully simulated the orchestration flow!"}
            
        query = state.get("user_query", "")
        ds_info = state.get("dataset_info", {})
        ds_name = ds_info.get("name", "Unknown")
        results = state.get("execution_results", {}).get("output", "No results.")
        
        prompt = f"""
        You are the Writer Agent for NeuroFlow AI.
        Your job is to write a final, professional scientific research report in Markdown format.
        
        Research Query: {query}
        Dataset Used: {ds_name} (from OpenML)
        
        Execution Results & Metrics:
        {results}
        
        Write a concise report containing:
        # Title
        ## Abstract
        ## Methodology
        ## Results
        ## Conclusion
        
        Return ONLY the Markdown report text.
        """
        
        response = self.llm.invoke(prompt)
        
        return {"report": response.content}
