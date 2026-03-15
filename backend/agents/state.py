from typing import TypedDict, Dict, Any, List

class ContractState(TypedDict):
    document_text: str
    vector_store: Any
    extracted_data: Dict[str, Any]
    internal_policies: List[str]
    risk_assessment: str
    regulatory_risks: str # NEW: Stores live internet research
    remediated_clauses: str
    approval_status: str
    revision_notes: str