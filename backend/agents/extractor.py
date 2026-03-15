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

def extractor_agent(state: ContractState) -> ContractState:
    print("--- [Agent 1] Extractor is querying the FAISS database ---")
    
    vector_store = state.get("vector_store")
    
    if not vector_store:
        # Fallback just in case we pass a tiny string instead of a PDF
        print("    -> No vector store found. Falling back to raw text.")
        context = state.get("document_text", "")
    else:
        print("    -> Searching massive document for specific clauses...")
        
        # 1. Define the exact things we need to find in the 500 pages
        queries = [
            "Who are the parties involved in this agreement?",
            "What is the effective date of the contract?",
            "What is the governing law or jurisdiction?",
            "What are the payment terms, pricing, or invoices?"
        ]
        
        relevant_chunks = []
        
        # 2. Ask FAISS to find the top 2 most relevant chunks for EACH question
        for q in queries:
            docs = vector_store.similarity_search(q, k=2)
            for d in docs:
                relevant_chunks.append(d.page_content)
        
        # 3. Combine them and remove duplicates so we don't waste tokens
        context = "\n\n---\n\n".join(list(set(relevant_chunks)))
        print("    -> Relevant clauses successfully retrieved from FAISS.")

    sys_msg = SystemMessage(content="""
    You are an expert Legal Data Extractor. 
    Read the provided 'Contract Excerpts' (which were retrieved from a larger document).
    Extract: 1. Parties 2. Effective Date 3. Governing Law 4. Payment Terms. 
    Keep it brief and factual.
    """)
    
    user_msg = HumanMessage(content=f"Contract Excerpts:\n{context}")
    
    response = llm.invoke([sys_msg, user_msg])
    state["extracted_data"] = {"summary": response.content}
    
    return state
    print(f"\n[AGENT 1 RAW OUTPUT]:\n{response.content}\n")