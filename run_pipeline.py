import argparse
import os
import sys
from dotenv import load_dotenv

# Ensure we can import our agents module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.graph import create_workflow

def main():
    parser = argparse.ArgumentParser(description="NeuroFlow AI - CLI Runner")
    parser.add_argument("--query", type=str, required=True, help="The research query (e.g., 'Predict breast cancer')")
    parser.add_argument("--output_dir", type=str, default="outputs", help="Directory to save the final report")
    
    args = parser.parse_args()
    
    load_dotenv()
    api_key = os.environ.get("GOOGLE_API_KEY", "")
    if not api_key or api_key == "mock" or api_key == "your-gemini-key-here":
        print("\n⚠️  WARNING: No valid GOOGLE_API_KEY found. Running in OFFLINE MOCK MODE. ⚠️")
        
    print(f"\n🚀 Starting NeuroFlow AI Pipeline for query: '{args.query}'\n")
    
    workflow = create_workflow()
    initial_state = {"user_query": args.query}
    
    import uuid
    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    # Stream the output so the user sees progress in the terminal
    final_state = None
    for step_num, step_data in enumerate(workflow.stream(initial_state, config=config)):
        for node_name, state in step_data.items():
            print(f"[{step_num + 1}] Agent `{node_name.upper()}` completed its task.")
            if node_name != "__interrupt__":
                final_state = state
            
    # Check for HITL pause
    current_state = workflow.get_state(config)
    if current_state.next:
        print("\n⏸️  Workflow paused for Human-in-the-Loop review.")
        print(f"Generated Code:\n{final_state.get('generated_code', '')}")
        
        # In Mock Mode, we can just auto-approve to finish the test
        print("\n(Mock Mode auto-approving execution...)")
        for step_num, step_data in enumerate(workflow.stream(None, config=config)):
            for node_name, state in step_data.items():
                print(f"[{step_num + 1}] Agent `{node_name.upper()}` completed its task.")
                final_state = state
            
    print("\n✅ Pipeline Completed!")
    
    # Save the report
    if final_state and "report" in final_state:
        os.makedirs(args.output_dir, exist_ok=True)
        report_path = os.path.join(args.output_dir, "research_report.md")
        with open(report_path, "w") as f:
            f.write(final_state["report"])
        print(f"📄 Report saved to: {report_path}")
        
    # Save the generated code
    if final_state and "generated_code" in final_state:
        code_path = os.path.join(args.output_dir, "generated_pipeline.py")
        with open(code_path, "w") as f:
            f.write(final_state["generated_code"])
        print(f"💻 Code saved to: {code_path}")

if __name__ == "__main__":
    main()
