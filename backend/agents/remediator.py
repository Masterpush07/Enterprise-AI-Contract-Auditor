import os
import sys
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .state import ContractState

# Import our new Redline Tool!
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from tools.redline_diff import generate_redline

load_dotenv()

llm = ChatOpenAI(
    model="llama3.1-8b", 
    api_key=os.getenv("CEREBRAS_API_KEY"),
    base_url="https://api.cerebras.ai/v1"
)

def remediator_agent(state: ContractState) -> ContractState:
    print("--- [Agent 4] Remediation Agent is drafting new clauses ---")
    
    # 1. Gather all the context
    original_summary = state.get("extracted_data", {}).get("summary", "")
    risks = state.get("risk_assessment", "")
    feedback = state.get("revision_notes", "")
    
    # 2. Instruct the AI to draft the new clauses
    sys_msg = SystemMessage(content="""
    You are an Expert Corporate Legal Drafter.
    Read the 'Risk Report' and rewrite the necessary clauses to fix all compliance issues.
    Do not explain your changes, just provide the final updated contract clauses.
    """)
    
    user_prompt = f"Original Contract Summary:\n{original_summary}\n\nRisk Report:\n{risks}"
    if feedback:
        print(f"    -> [Revising based on feedback from Approver]")
        user_prompt += f"\n\nSenior Approver Feedback:\n{feedback}\nFix these specific issues."
        
    user_msg = HumanMessage(content=user_prompt)
    
    # 3. Generate the new text
    response = llm.invoke([sys_msg, user_msg])
    new_draft = response.content
    
    # 4. 🔥 THE NEW UPGRADE: Generate the Redline Diff!
    print("    -> 📝 Running Diff/Redline utility tool...")
    redline_report = generate_redline(original_summary, new_draft)
    
    # 5. Combine the new draft and the redline report into one beautiful output
    final_output = f"{new_draft}\n\n=== 🔍 AUTOMATED REDLINE DIFF ===\n{redline_report}"
    
    state["remediated_clauses"] = final_output
    return state