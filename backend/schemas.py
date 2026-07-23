from pydantic import BaseModel
from typing import List, Dict, Any, Optional

class ResearchRequest(BaseModel):
    query: str
    
class ResearchResponse(BaseModel):
    query: str
    plan: List[str]
    dataset_info: Dict[str, Any]
    generated_code: str
    execution_results: Dict[str, Any]
    report: Optional[str] = None
    errors: Optional[List[str]] = []
