import os
from dotenv import load_dotenv
from agents.graph import create_workflow

def main():
    load_dotenv()
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY is not set in the environment or .env file.")
        return
        
    app = create_workflow()
    
    query = "Predict breast cancer using the UCI breast cancer dataset"
    print(f"Starting AutoML-Researcher for query: '{query}'\n")
    
    initial_state = {"user_query": query}
    
    for step_num, step_data in enumerate(app.stream(initial_state)):
        for node_name, state in step_data.items():
            print(f"--- Step {step_num + 1}: {node_name.upper()} ---")
            if "plan" in state and node_name == "planner":
                print("Generated Plan:")
                for i, task in enumerate(state["plan"]):
                    print(f"  {i+1}. {task}")
            
            if "dataset_info" in state and node_name == "dataset":
                print(f"Selected Dataset: {state['dataset_info']['name']}")
                
            if "generated_code" in state and node_name == "coder":
                print("Generated Code Snippet:")
                print(state["generated_code"][:200] + "...\n")
                
            if "execution_results" in state and node_name == "executor":
                print("Execution Results:")
                print(state["execution_results"]["output"])
            print("-" * 40 + "\n")

if __name__ == "__main__":
    main()
