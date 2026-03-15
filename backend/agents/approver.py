import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .state import ContractState

load_dotenv()

llm = ChatOpenAI(
    model="llama3.1-8b", 
    api_key=os.getenv("CEREBRAS_API_KEY"),
    base_url="https://api.cerebras.ai/v1"
)

def approver_agent(state: ContractState) -> ContractState:
    print("--- [Agent 5] Senior Approver is reviewing the drafts ---")
    
    risks = state.get("risk_assessment", "")
    drafts = state.get("remediated_clauses", "")
    
    sys_msg = SystemMessage(content="""
    You are the Senior Legal Approver. Review the 'Drafted Clauses' against the original 'Risk Report'.
    Did the Drafter fix all the issues? 
    If yes, respond EXACTLY with: APPROVED
    If no, respond with: REJECTED | [Explain exactly what they missed so they can fix it]
    """)
    
    user_msg = HumanMessage(content=f"Risk Report:\n{risks}\n\nDrafted Clauses:\n{drafts}")
    response = llm.invoke([sys_msg, user_msg]).content
    
    if response.startswith("APPROVED"):
        state["approval_status"] = "APPROVED"
        state["revision_notes"] = ""
    else:
        state["approval_status"] = "REJECTED"
        # Extract the reason for rejection to send back to the Drafter
        state["revision_notes"] = response.replace("REJECTED |", "").strip()
        
    return state