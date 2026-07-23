from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from .state import WorkflowState
from .planning_agent import PlanningAgent
from .dataset_agent import DatasetAgent
from .coding_agent import CodingAgent
from .evaluation_agent import EvaluationAgent
from .writer_agent import WriterAgent
import io
import contextlib

def execute_code(state: WorkflowState):
    """Executes the generated code and captures output."""
    code = state.get("generated_code", "")
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            exec(code, {})
        res = {"status": "success", "output": output.getvalue()}
    except Exception as e:
        res = {"status": "error", "output": str(e)}
        
    return {"execution_results": res}

def create_workflow():
    builder = StateGraph(WorkflowState)
    
    # Initialize agents
    planner = PlanningAgent()
    dataset = DatasetAgent()
    coder = CodingAgent()
    evaluator = EvaluationAgent()
    writer = WriterAgent()
    
    # Add nodes
    builder.add_node("planner", planner.invoke)
    builder.add_node("dataset", dataset.invoke)
    builder.add_node("coder", coder.invoke)
    builder.add_node("evaluator", evaluator.invoke)
    builder.add_node("executor", execute_code)
    builder.add_node("writer", writer.invoke)
    
    # Define edges
    builder.add_edge(START, "planner")
    builder.add_edge("planner", "dataset")
    builder.add_edge("dataset", "coder")
    builder.add_edge("coder", "evaluator")
    builder.add_edge("evaluator", "executor")
    builder.add_edge("executor", "writer")
    builder.add_edge("writer", END)
    
    memory = MemorySaver()
    return builder.compile(checkpointer=memory, interrupt_before=["executor"])
