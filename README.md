# ⚖️ Enterprise AI Contract Auditor

![Python Version](https://img.shields.io/badge/python-3.10%2B-blue)
![LangGraph](https://img.shields.io/badge/LangGraph-Agentic_Framework-orange)
![VectorDB](https://img.shields.io/badge/Supabase%20%7C%20FAISS-RAG-green)
![LLM](https://img.shields.io/badge/Cerebras-Llama_3.1_8B-black)
![License](https://img.shields.io/badge/License-MIT-blue.svg)

## 📋 Table of Contents
1. [Executive Summary](#-executive-summary)
2. [System Architecture and Data Flow](#-system-architecture-and-data-flow)
3. [The LangGraph Agentic Framework](#-the-langgraph-agentic-framework)
4. [Why RAG? (The Enterprise Advantage)](#-why-rag-the-enterprise-advantage)
5. [Technology Stack](#-technology-stack)
6. [Local Development & Setup](#-local-development--setup)
7. [Security & Compliance](#-security--compliance)
8. [Contributors](#-contributors)
9. [Future Enhancements](#-future-enhancements)
10. [License](#-license)

---

## 🚀 Executive Summary
The **Enterprise AI Contract Auditor** is a production-grade, multi-agent AI system designed to streamline B2B vendor contract reviews and risk mitigation. 

By taking a user's uploaded PDF or unstructured contract text, the system autonomously orchestrates a team of specialized AI agents to extract key terms, cross-reference internal company policies via a secure vault, check live regulatory compliance, and automatically draft redlined counter-clauses. This tool implements a "Zero-Touch Remediation" philosophy, reducing the hours traditionally spent on manual contract audits to mere seconds.

---

## 🏗️ System Architecture and Data Flow

The system operates on a state-machine pipeline orchestrated by LangGraph. Information is systematically gathered into a shared state, refined, and passed down the chain of command across decoupled microservices.

```mermaid
graph TD
    A[User Input via Next.js UI] --> B[Flask / LangGraph Orchestrator]
    B --> C(Agent 1: Extractor)
    C -->|Read Chunks| D[(FAISS: Temp Memory)]
    C -->|Contract Summary| E(Agent 2: Regulatory Expert)
    E -->|Live Web Search| F[DuckDuckGo Tool]
    E -->|Web Warnings| G(Agent 3: Policy Expert)
    G -->|Secure HTTP Query| H[FastMCP Server]
    H -->|Vector Search| I[(Supabase: Company Policies)]
    G -->|Corporate Rules| J(Agent 4: Risk Assessor)
    J -->|Risk Report| K(Agent 5: Remediator)
    K -->|Drafts & Redlines| L(Agent 6: Approver)
    L -->|Final Summary| M(Agent 7: Auditor)
    M -->|Immutable Receipt| N[(Supabase: Agent Logs)]
    M --> O[Final JSON Response to UI]
```

**Data Flow Summary:**
1. **Intake & Extraction:** User submits a contract. It is chunked into FAISS memory. Agent 1 extracts core facts (e.g., jurisdiction, payment terms).
2. **Regulatory & Policy Research:** Agent 2 checks the live web for state/country laws. Agent 3 uses FastMCP to pull exact internal company rules from Supabase.
3. **Risk & Remediation:** Agent 4 flags collisions between the contract and company rules. Agent 5 rewrites non-compliant clauses and generates mathematical redline diffs.
4. **Approval & Auditing:** Agent 6 reviews the drafts, forces rewrites if necessary, and writes an Executive Summary. Agent 7 logs the final transaction into the database.

---

## 🤖 The LangGraph Agentic Framework

Instead of relying on a single monolithic LLM prompt, this system utilizes **LangGraph** to enforce separation of concerns. The workload is divided among seven distinct personas:

* **Extractor Agent:** Reads temporary FAISS memory to pull out specific facts based on predefined queries.
* **Regulatory Expert Agent:** Equipped with a **DuckDuckGo Tool**, it searches the live internet for recent legal warnings or precedents based on extracted geographies.
* **Policy Expert Agent:** Equipped with a **FastMCP Tool**, it retrieves exact corporate rules from the Supabase vector database securely.
* **Risk Assessor Agent:** Analyzes the collision between vendor terms, live laws, and company policies to generate a formal risk report. (Zero external tools used; pure reasoning).
* **Remediator Agent:** Deletes non-compliant text, drafts legally sound counter-clauses, and utilizes a Python `difflib` tool to generate visual redlines.
* **Approver Agent:** The "Senior Counsel." Reviews the drafts, kicks back rejected clauses in a cyclical graph loop, and synthesizes a final Executive Summary.
* **Auditor Agent:** Packages the final approved data and securely logs the transaction into PostgreSQL for a permanent legal paper trail.

---

## 🧠 Why RAG? (The Enterprise Advantage)

Large Language Models (LLMs) are prone to forgetting context in massive documents or hallucinating corporate rules. This project utilizes a **Dual-RAG (Retrieval-Augmented Generation)** architecture to solve this:

1.  **Short-Term RAG (FAISS):** The uploaded vendor contract is shredded into chunks and stored in temporary RAM. This prevents context window overflow, saves API costs, and ensures untrusted vendor data is wiped cleanly after every audit.
2.  **Long-Term RAG (Supabase pgvector):** The company's static legal playbooks and HR policies are permanently vectorized. Using HuggingFace Embeddings, the system matches the *meaning* of the vendor's terms to the exact corporate rule.
3.  **Traceability:** Every decision, redline, and approval is mathematically traceable to the internal rulebook and permanently logged, ensuring complete auditability.

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Framework** | LangGraph | Multi-agent state machine orchestration and cyclical routing. |
| **LLM** | Llama 3.1 8B (Cerebras) | Ultra-fast inference engine for agent reasoning and drafting. |
| **Short-Term DB** | FAISS | Local, in-memory vector store for processing the live contract. |
| **Long-Term DB** | Supabase (PostgreSQL) | Persistent storage for company policies (`pgvector`) and audit logs. |
| **Secure Tooling** | FastMCP | Model Context Protocol server for secure, password-isolated database retrieval. |
| **Backend** | Flask | API bridging the AI workflow to the client application. |
| **Frontend** | Next.js & Tailwind | React-based UI for document upload and JSON result visualization. |

---

## 💻 Local Development & Setup

### Prerequisites
* Python 3.10+
* Node.js & npm
* Cerebras API Key
* Supabase Instance (Local or Cloud)

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/enterprise-contract-auditor.git
   cd enterprise-contract-auditor
   ```

2. **Start the FastMCP Server (The Vault):**
   ```bash
   cd mcp_server
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   python server.py
   ```
   *Runs on http://localhost:8000*

3. **Start the Flask Backend (The Brain):**
   Open a new terminal window.
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python app.py
   ```
   *Runs on http://localhost:5000*

4. **Start the Next.js UI:**
   Open a new terminal window.
   ```bash
   cd frontend
   npm install
   npm run dev
   ```
   *Runs on http://localhost:3000*

5. **Environment Variables:**
   Ensure your `.env` files in both the `backend` and `mcp_server` directories contain your `CEREBRAS_API_KEY` and Supabase credentials.

---

## 🔒 Security & Compliance

* **Credential Isolation:** LangGraph agents do not possess raw database passwords. All policy queries pass securely through the FastMCP layer via HTTP requests.
* **Stateless Processing:** Untrusted vendor contracts are processed entirely in temporary RAM and never pollute the company's master database.
* **Immutable Paper Trail:** Every decision, redline, and approval is hashed and stored in the `agent_logs` table by the Auditor Agent, providing a flawless defense during future legal discovery.

---

## 🤝 Contributors

**Lead Architect & Developer** - PUSHPANATHAN N

Contributions, issues, and feature requests are welcome!

---

## 🚀 Future Enhancements

* **Human-in-the-Loop (HITL):** Pause the LangGraph state machine at the Approver agent to allow a physical human lawyer to review and click "Approve" before drafting the final JSON.
* **Multi-Document Comparison:** Allow the Extractor to compare a Master Service Agreement (MSA) against a subsequent Statement of Work (SOW) simultaneously to detect cross-document contradictions.
* **Automated Slack/Teams Alerts:** Trigger a FastMCP tool that automatically pings the Sales or Legal Slack channel with the Executive Summary once an audit is finalized.

---

## 📄 License
This project is licensed under the MIT License. See the `LICENSE` file for details.
