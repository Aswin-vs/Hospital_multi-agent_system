import json
import os
from app.agents.faq_agent import faq_agent

def evaluate():
    test_set_path = os.path.join(os.path.dirname(__file__), "..", "app", "rag", "test_set.json")
    with open(test_set_path, "r") as f:
        qa_pairs = json.load(f)
        
    print(f"Loaded {len(qa_pairs)} Q&A pairs for evaluation.")
    print("In a full run, we would pass these through the RAGAS framework using `ragas.evaluate()`.")
    print("For this smoke test, we will just manually query the agent for the first 3 questions.\n")
    
    for i, pair in enumerate(qa_pairs[:3]):
        q = pair["question"]
        gt = pair["ground_truth"]
        
        print(f"Q: {q}")
        print(f"Ground Truth: {gt}")
        
        # Invoke FAQ Agent
        result = faq_agent.invoke({"messages": [("user", q)]})
        agent_answer = result["messages"][-1].content
        print(f"Agent Answer: {agent_answer}\n")
        print("-" * 50)

if __name__ == "__main__":
    evaluate()
