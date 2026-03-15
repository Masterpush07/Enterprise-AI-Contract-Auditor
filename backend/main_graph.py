import warnings
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END

from agents.state import ContractState
from agents.extractor import extractor_agent
from agents.policy_expert import policy_agent
from agents.regulatory_expert import regulatory_agent # NEW IMPORT
from agents.risk_assessor import risk_assessor_agent
from agents.remediator import remediator_agent
from agents.approver import approver_agent
from agents.auditor import auditor_agent

warnings.filterwarnings("ignore", category=UserWarning, module="pydantic")
load_dotenv()

def route_approval(state: ContractState):
    if state.get("approval_status") == "APPROVED":
        print("--- ROUTING: Drafts Approved. Sending to Auditor. ---")
        return "audit"
    else:
        print("--- ROUTING: Drafts Rejected. Sending back to Agent 4. ---")
        return "rewrite"

# Build the Graph
workflow = StateGraph(ContractState)

# Add all SEVEN agents
workflow.add_node("extractor", extractor_agent)
workflow.add_node("regulatory_expert", regulatory_agent) # NEW NODE
workflow.add_node("policy_expert", policy_agent)
workflow.add_node("risk_assessor", risk_assessor_agent)
workflow.add_node("remediator", remediator_agent)
workflow.add_node("approver", approver_agent)
workflow.add_node("auditor", auditor_agent)

# Set the flow
workflow.set_entry_point("extractor")
workflow.add_edge("extractor", "regulatory_expert") # Extractor -> Regulatory
workflow.add_edge("regulatory_expert", "policy_expert") # Regulatory -> Policy
workflow.add_edge("policy_expert", "risk_assessor")
workflow.add_edge("risk_assessor", "remediator")
workflow.add_edge("remediator", "approver") 

# Conditional Edge
workflow.add_conditional_edges(
    "approver", 
    route_approval, 
    {
        "audit": "auditor",
        "rewrite": "remediator"
    }
)

workflow.add_edge("auditor", END)
app = workflow.compile()