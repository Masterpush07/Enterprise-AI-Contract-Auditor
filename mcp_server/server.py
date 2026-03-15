import os
import sys
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP
from supabase import create_client, Client

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'backend'))
load_dotenv(os.path.join(backend_dir, '.env'))

sys.path.append(backend_dir)
from vector_store import get_embedding_model

# THE FIX: The port is now defined in the FastMCP initialization!
mcp = FastMCP("EnterprisePolicyServer", port=8000)

supabase_url = os.getenv("SUPABASE_URL")
supabase_key = os.getenv("SUPABASE_SERVICE_KEY")
supabase: Client = create_client(supabase_url, supabase_key)

@mcp.tool()
def search_company_policies(query: str) -> str:
    """Searches the secure enterprise database for internal company policies."""
    print(f"🔒 [MCP SERVER] Received secure query: {query}")
    
    embedder = get_embedding_model()
    query_vector = embedder.embed_query(query)
    
    response = supabase.rpc(
        'match_document_chunks',
        {'query_embedding': query_vector, 'match_threshold': 0.3, 'match_count': 3}
    ).execute()
    
    if not response.data:
        return "No specific internal policies found for this query."
        
    found_rules = [match["chunk_content"] for match in response.data]
    print("🔒 [MCP SERVER] Policies found. Sending back over HTTP.")
    return "\n".join(found_rules)

if __name__ == "__main__":
    print("🟢 Starting Enterprise MCP Server on port 8000...")
    # Run the server using HTTP/SSE transport
    mcp.run(transport="sse")