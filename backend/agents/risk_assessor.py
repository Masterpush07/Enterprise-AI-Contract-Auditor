import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from .state import ContractState

load_dotenv()

# Initialize the LLM specifically for this agent
llm = ChatOpenAI(
    model="llama3.1-8b", 
    api_key=os.getenv("CEREBRAS_API_KEY"),
    base_url="https://api.cerebras.ai/v1"
)

def risk_assessor_agent(state: ContractState) -> ContractState:
    print("--- [Agent 3] Risk Assessor is analyzing conflicts ---")
    
    # Grab the data gathered by Agent 1 and Agent 2
    extracted = state.get("extracted_data", {}).get("summary", "")
    policies = "\n".join(state.get("internal_policies", []))
    web_risks = state.get("regulatory_risks", "")
    
    # Instruct the AI to act as a strict auditor
    sys_msg = SystemMessage(content="""
    You are an expert Corporate Risk Auditor.
    Compare the provided 'Contract Summary' against the 'Company Policies'.
    Identify any specific violations or risks. 
    List each risk clearly with a brief explanation. If there are no risks, state 'No risks found'.
    """)
    
    user_msg = HumanMessage(content=f"Contract Summary:\n{extracted}\n\nCompany Policies:\n{policies}\n\nExternal Web Risks:\n{web_risks}")
    
    # Generate the risk report
    response = llm.invoke([sys_msg, user_msg])
    
    # Save the report to our shared state
    state["risk_assessment"] = response.content
    return state