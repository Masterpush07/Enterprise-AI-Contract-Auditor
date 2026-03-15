from flask import Flask, request, jsonify
from flask_cors import CORS
import pypdf 
import os

from main_graph import app as agent_workflow
from rag.document_processor import process_massive_document # NEW: Import your RAG engine

app = Flask(__name__)
CORS(app)

@app.route('/api/audit', methods=['POST'])
def audit_contract():
    print("\n--- 🟢 New API Request Received ---")
    
    contract_text = ""
    
    # 1. Check if a PDF file was uploaded
    if 'file' in request.files:
        file = request.files['file']
        if file and file.filename.endswith('.pdf'):
            print(f"Processing uploaded PDF: {file.filename}")
            try:
                pdf_reader = pypdf.PdfReader(file)
                for page in pdf_reader.pages:
                    extracted = page.extract_text()
                    if extracted:
                        contract_text += extracted + "\n"
                print("PDF text extraction successful.")
            except Exception as e:
                print(f"Error reading PDF: {e}")
                return jsonify({"error": "Failed to read the PDF file."}), 400

    # 2. Fallback: Check if raw text was sent instead
    if not contract_text and request.is_json:
        data = request.json
        contract_text = data.get('contract_text', '')
        if contract_text:
            print("Processing raw text input.")

    # 3. Validation
    if not contract_text.strip():
        return jsonify({"error": "No contract text or valid PDF provided."}), 400
        
    # 4. 🔥 RAG PIPELINE: Convert the massive text into a FAISS Vector Store!
    try:
        vector_store = process_massive_document(contract_text)
    except Exception as e:
        print(f"Error building FAISS index: {e}")
        return jsonify({"error": "Failed to process the document into RAG database."}), 500

    # 5. Set up the initial state for our agents
    initial_state = {
        "document_text": contract_text,
        "vector_store": vector_store, # NEW: Pass the RAM database to the agents
        "extracted_data": {},
        "internal_policies": [],
        "risk_assessment": "",
        "remediated_clauses": "",
        "approval_status": "",
        "revision_notes": ""
    }
    
    try:
        # 6. Trigger the 6-agent workflow!
        print("Running LangGraph Agents...")
        # Recursion limit prevents infinite arguing loops!
        final_state = agent_workflow.invoke(initial_state, {"recursion_limit": 50})
        
        # 7. Package the results cleanly
        response_data = {
            "status": "success",
            "extracted_data": final_state.get("extracted_data"),
            "risk_assessment": final_state.get("risk_assessment"),
            "remediated_clauses": final_state.get("remediated_clauses"),
            "approval_status": final_state.get("approval_status")
        }
        
        print("--- 🔴 Request Processed Successfully ---")
        return jsonify(response_data), 200
        
    except Exception as e:
        print(f"Error during agent execution: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    print("Starting Flask API Server on http://localhost:5000")
    app.run(debug=True, port=5000)