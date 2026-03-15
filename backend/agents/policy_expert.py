import asyncio
from .state import ContractState
from mcp import ClientSession
from mcp.client.sse import sse_client

async def fetch_from_mcp(query: str) -> str:
    """Securely connects to the standalone MCP server via HTTP/SSE."""
    async with sse_client("http://localhost:8000/sse") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool("search_company_policies", arguments={"query": query})
            return result.content[0].text

def policy_agent(state: ContractState) -> ContractState:
    print("--- [Agent 2] Internal Policy Expert is querying the MCP Server ---")
    
    search_query = state.get("extracted_data", {}).get("summary", "")
    if not search_query:
        state["internal_policies"] = ["No query provided."]
        return state
        
    print("    -> 🌐 Connecting to MCP Server over HTTP...")
    
    try:
        mcp_response = asyncio.run(fetch_from_mcp(search_query))
        found_rules = mcp_response.split('\n')
        print("    -> 📦 Secure policies received from MCP Server!")
    except Exception as e:
        print(f"    -> ❌ MCP Connection Failed: {e}")
        found_rules = ["Error reaching MCP Server."]
        
    state["internal_policies"] = found_rules
    return state