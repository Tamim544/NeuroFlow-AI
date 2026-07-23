from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import asyncio
import json
import sys
import os

# Add the parent directory to sys.path to allow importing agents
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.schemas import ResearchRequest, ResearchResponse
from agents.graph import create_workflow

load_dotenv()

app = FastAPI(title="NeuroFlow AI API Gateway")

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the LangGraph workflow
workflow = create_workflow()

@app.get("/")
def read_root():
    return {"message": "Welcome to NeuroFlow AI / AutoML-Researcher"}

@app.post("/api/research", response_model=ResearchResponse)
async def run_research(request: ResearchRequest):
    """
    Synchronous REST endpoint to run the full workflow.
    """
    initial_state = {"user_query": request.query}
    
    # We will just run it to completion for the REST endpoint
    final_state = workflow.invoke(initial_state)
    
    return ResearchResponse(
        query=request.query,
        plan=final_state.get("plan", []),
        dataset_info=final_state.get("dataset_info", {}),
        generated_code=final_state.get("generated_code", ""),
        execution_results=final_state.get("execution_results", {}),
        report=final_state.get("report", ""),
        errors=final_state.get("errors", [])
    )

import uuid

@app.websocket("/ws/research")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time streaming of agent activity.
    The client sends a JSON with {"query": "..."}
    The server streams back step-by-step updates.
    """
    await websocket.accept()
    try:
        data = await websocket.receive_text()
        request_data = json.loads(data)
        query = request_data.get("query", "")
        
        await websocket.send_text(json.dumps({"type": "info", "message": f"Starting workflow for query: {query}"}))
        
        initial_state = {"user_query": query}
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}
        
        # Helper function to stream and send updates
        async def stream_and_send(input_data):
            for step_num, step_data in enumerate(workflow.stream(input_data, config=config)):
                for node_name, state in step_data.items():
                    update = {
                        "type": "agent_update",
                        "step": step_num + 1,
                        "agent": node_name,
                        "state_update": {}
                    }
                    if node_name == "planner" and "plan" in state:
                        update["state_update"]["plan"] = state["plan"]
                    elif node_name == "dataset" and "dataset_info" in state:
                        update["state_update"]["dataset"] = state["dataset_info"]["name"]
                    elif node_name == "coder" and "generated_code" in state:
                        update["state_update"]["code"] = state["generated_code"]
                    elif node_name == "evaluator" and "generated_code" in state:
                        update["state_update"]["code"] = state["generated_code"]
                    elif node_name == "executor" and "execution_results" in state:
                        update["state_update"]["results"] = state["execution_results"]
                    elif node_name == "writer" and "report" in state:
                        update["state_update"]["report"] = state["report"]
                        
                    await websocket.send_text(json.dumps(update))
                    await asyncio.sleep(0.5)

        # Initial stream
        await stream_and_send(initial_state)
        
        # Check if paused
        state = workflow.get_state(config)
        if state.next:
            await websocket.send_text(json.dumps({"type": "paused", "message": "Waiting for human approval"}))
            
            # Wait for client to send approve/reject
            resume_data_str = await websocket.receive_text()
            resume_data = json.loads(resume_data_str)
            
            if resume_data.get("action") == "approve":
                await websocket.send_text(json.dumps({"type": "info", "message": "Code approved. Resuming execution..."}))
                await stream_and_send(None) # Resume with None
            else:
                await websocket.send_text(json.dumps({"type": "error", "message": "Code rejected by user. Terminating."}))
                return
                
        await websocket.send_text(json.dumps({"type": "completed", "message": "Workflow finished."}))
        
    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        await websocket.send_text(json.dumps({"type": "error", "message": str(e)}))
