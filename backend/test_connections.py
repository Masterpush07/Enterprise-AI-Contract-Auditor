import os
from dotenv import load_dotenv
from supabase import create_client, Client
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

# Load the environment variables from your .env file
load_dotenv()

def test_supabase():
    print("--- Testing Supabase Connection ---")
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ Error: Supabase keys not found in .env file.")
        return

    try:
        # Initialize Supabase client
        supabase: Client = create_client(supabase_url, supabase_key)
        
        # Test query: Fetch data from the documents table
        response = supabase.table("documents").select("*").limit(1).execute()
        print("✅ Supabase connected successfully!")
        print(f"Data in 'documents' table (should be empty): {response.data}")
    except Exception as e:
        print(f"❌ Supabase connection failed: {e}")

def test_cerebras():
    print("\n--- Testing Cerebras Inference ---")
    cerebras_api_key = os.getenv("CEREBRAS_API_KEY")
    
    if not cerebras_api_key:
        print("❌ Error: Cerebras API key not found in .env file.")
        return

    try:
        # Initialize Cerebras using the OpenAI compatible endpoint
        llm = ChatOpenAI(
            model="gpt-oss-120b", 
            api_key=cerebras_api_key,
            base_url="https://api.cerebras.ai/v1"
        )
        
        # Send a quick test message
        messages = [HumanMessage(content="Hello! Please reply with a short, one-sentence greeting.")]
        response = llm.invoke(messages)
        
        print("✅ Cerebras connected successfully!")
        print(f"AI Response: {response.content}")
    except Exception as e:
        print(f"❌ Cerebras connection failed: {e}")

if __name__ == "__main__":
    test_supabase()
    test_cerebras()