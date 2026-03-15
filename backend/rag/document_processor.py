from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
import sys
import os

# Ensure we can import from the parent backend folder
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from vector_store import get_embedding_model

def process_massive_document(raw_text: str) -> FAISS:
    """
    Takes a massive document, chunks it, and builds a searchable 
    temporary FAISS vector database in RAM.
    """
    print("--- ⚙️ [RAG Pipeline] Shredding and Chunking Massive Document ---")
    
    # 1. Configure the text splitter (1000 characters per chunk, 200 overlap)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
    )
    
    # 2. Split the text
    chunks = text_splitter.split_text(raw_text)
    print(f"    -> Document split into {len(chunks)} searchable chunks.")
    
    # 3. Load the local embedding model
    embedder = get_embedding_model()
    
    # 4. Create the high-speed temporary vector store
    print("    -> Building temporary FAISS vector store in RAM...")
    vector_store = FAISS.from_texts(chunks, embedder)
    
    return vector_store