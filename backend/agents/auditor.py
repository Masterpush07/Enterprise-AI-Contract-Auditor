import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .state import ContractState

# Import our database connection
from vector_store import get_supabase_client

load_dotenv()

llm = ChatOpenAI(
    model="llama3.1-8b", 
    api_key=os.getenv("CEREBRAS_API_KEY"),
    base_url="https://api.cerebras.ai/v1"
)

def auditor_agent(state: ContractState) -> ContractState:
    print("--- [Agent 6] Enterprise Auditor is logging the transaction ---")
    
    supabase = get_supabase_client()
    
    # 1. Ask the AI to create a clean JSON summary of the whole debate
    sys_msg = SystemMessage(content="""
    You are a Corporate Compliance Auditor. 
    Summarize the contract review process. 
    Respond strictly with valid JSON only. Do not add markdown or extra text.
    Format: {"summary": "brief summary of what was fixed", "issues_resolved": number_of_issues}
    """)
    
    user_msg = HumanMessage(content=f"Risks:\n{state.get('risk_assessment')}\n\nFixes:\n{state.get('remediated_clauses')}")
    response = llm.invoke([sys_msg, user_msg]).content
    
    # Clean the output in case the LLM adds ```json formatting
    clean_json = response.replace("```json", "").replace("```", "").strip()
    
    try:
        audit_details = json.loads(clean_json)
    except json.JSONDecodeError:
        # Fallback just in case the AI format breaks
        audit_details = {"summary": "Could not parse AI summary.", "raw_text": clean_json}
    
    # 2. Create a record in the 'documents' table to link the log to
    doc_res = supabase.table("documents").insert({
        "title": "Vendor Agreement - TechCorp (Auto-Audited)",
        "status": "clean"
    }).execute()
    
    doc_id = doc_res.data[0]["id"]
    
    # 3. Save the official audit log to the PostgreSQL 'agent_logs' table
    supabase.table("agent_logs").insert({
        "document_id": doc_id,
        "agent_name": "Multi-Agent System",
        "action": "Contract Reviewed and Remediated",
        "details": audit_details
    }).execute()
    
    print(f"✅ Audit Log successfully saved to PostgreSQL! (Doc ID: {doc_id})")
    
    return state