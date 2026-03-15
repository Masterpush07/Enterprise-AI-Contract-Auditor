import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_community.tools import DuckDuckGoSearchRun # NEW: Our Web Tool!
from .state import ContractState

load_dotenv()

llm = ChatOpenAI(
    model="llama3.1-8b", 
    api_key=os.getenv("CEREBRAS_API_KEY"),
    base_url="https://api.cerebras.ai/v1"
)

def regulatory_agent(state: ContractState) -> ContractState:
    print("--- [Agent 7] Regulatory Expert is checking live web laws ---")
    
    extracted = state.get("extracted_data", {}).get("summary", "")
    
    # 1. Initialize the Web Search Tool
    search_tool = DuckDuckGoSearchRun()
    
    # 2. Ask the LLM to figure out WHAT to search for based on the contract
    sys_msg_planner = SystemMessage(content="Read the contract summary and output ONLY the 'Governing Law' jurisdiction (e.g., 'State of Texas', 'India', 'New York'). Nothing else.")
    jurisdiction = llm.invoke([sys_msg_planner, HumanMessage(content=extracted)]).content.strip()
    
    print(f"    -> Target Jurisdiction identified: {jurisdiction}")
    
    # 3. USE THE TOOL: Search the live internet!
    print("    -> Searching the live web for recent contract laws...")
    search_query = f"recent commercial contract law updates or compliance risks in {jurisdiction} 2026"
    try:
        web_results = search_tool.invoke(search_query)
        print("    -> Live web data retrieved successfully.")
    except Exception as e:
        print(f"    -> Web search failed: {e}")
        web_results = "No external web data available."

    # 4. Analyze the contract against the live web data
    sys_msg_auditor = SystemMessage(content="""
    You are an External Regulatory Lawyer.
    Compare the 'Contract Summary' against the 'Live Web Research'.
    Identify any external compliance risks based on the real-world web data.
    If no major risks are found, state 'No external regulatory conflicts detected.'
    """)
    
    user_msg = HumanMessage(content=f"Contract Summary:\n{extracted}\n\nLive Web Research:\n{web_results}")
    
    response = llm.invoke([sys_msg_auditor, user_msg])
    state["regulatory_risks"] = response.content
    
    return state
    print(f"\n[AGENT 7 RAW OUTPUT]:\n{response.content}\n")