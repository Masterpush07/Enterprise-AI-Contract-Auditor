import os
from dotenv import load_dotenv
from supabase import create_client, Client
from langchain_huggingface import HuggingFaceEmbeddings

# Load environment variables
load_dotenv()

# ---------------------------------------------------------
# 1. Initialize Supabase Connection
# ---------------------------------------------------------
def get_supabase_client() -> Client:
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_SERVICE_KEY") # <-- New Admin Key!
    return create_client(supabase_url, supabase_key)

# ---------------------------------------------------------
# 2. Initialize the Local Embedding Model
# ---------------------------------------------------------
def get_embedding_model():
    print("Loading embedding model from local cache...")
    # This will load instantly now since you already downloaded it!
    return HuggingFaceEmbeddings(model_name="BAAI/bge-base-en-v1.5")

# ---------------------------------------------------------
# 3. Seed Supabase with Vector Data
# ---------------------------------------------------------
def seed_company_policies():
    supabase = get_supabase_client()
    embedder = get_embedding_model()

    # These are the "rules" our agents will use to audit the contract
    policies = [
        "All vendor contracts exceeding $10,000 must have a Net-60 payment term.",
        "Cloud data must only be stored on SOC2 compliant servers within the US.",
        "Governing Law for all agreements must be the State of Delaware or New York."
    ]

    print("\n--- Seeding Database with Internal Policies ---")
    
    # First, create a "Master Document" record in the 'documents' table
    doc_res = supabase.table("documents").insert({
        "title": "Internal Company Procurement Policy 2026",
        "status": "clean"
    }).execute()
    
    # Grab the unique ID of the document we just created
    doc_id = doc_res.data[0]["id"]
    print(f"Created Master Document Record ID: {doc_id}")

    # Now, loop through our policies, convert to vectors, and save to 'document_chunks'
    for chunk in policies:
        print(f"Embedding and saving: '{chunk}'")
        # Convert text to 768 dimensions
        vector = embedder.embed_query(chunk) 
        
        # Save the text AND the vector to Supabase
        supabase.table("document_chunks").insert({
            "document_id": doc_id,
            "chunk_content": chunk,
            "embedding": vector
        }).execute()
        
    print("\n✅ All policies embedded and successfully saved to Supabase!")

# ---------------------------------------------------------
# 4. Execution Block
# ---------------------------------------------------------
if __name__ == "__main__":
    seed_company_policies()