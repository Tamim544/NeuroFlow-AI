from typing import TypedDict, Annotated, List, Dict, Any
import operator

class WorkflowState(TypedDict):
    """
    The state of our NeuroFlow AI multi-agent workflow.
    """
    user_query: str
    plan: List[str]
    dataset_info: Dict[str, Any]
    generated_code: str
    execution_results: Dict[str, Any]
    evaluation_metrics: Dict[str, Any]
    report: str
    errors: List[str]
