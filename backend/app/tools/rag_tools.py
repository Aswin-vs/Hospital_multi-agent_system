import json
from langchain_core.tools import tool
from app.rag.retriever import retrieve_faq

@tool
def lookup_hospital_policy(query: str) -> str:
    """Searches the hospital knowledge base for policy information (e.g., visiting hours, insurance, etc.)."""
    try:
        docs = retrieve_faq(query, distance_threshold=1.2)
        
        if not docs:
            return json.dumps({"success": False, "reason": "I don't have that information. Please escalate."})
            
        context = "\n\n".join([f"Source: {doc.metadata.get('source', 'Unknown')}\nContent: {doc.page_content}" for doc in docs])
        return json.dumps({"success": True, "data": context})
    except Exception as e:
        return json.dumps({"success": False, "reason": str(e)})

RAG_TOOLS = [lookup_hospital_policy]
