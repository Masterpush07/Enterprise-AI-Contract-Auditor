import difflib

def generate_redline(original_text: str, revised_text: str) -> str:
    """
    Takes the original contract text and the AI's new drafted clauses,
    compares them line-by-line, and outputs a clean 'Track Changes' report.
    """
    # We use Python's built-in difflib to mathematically compare the strings
    d = difflib.Differ()
    diff = list(d.compare(original_text.splitlines(), revised_text.splitlines()))
    
    redline_output = []
    
    for line in diff:
        # If the line was removed from the original text
        if line.startswith('- '):
            redline_output.append(f"❌ DELETED: {line[2:].strip()}")
        # If the line was added by the AI
        elif line.startswith('+ '):
            redline_output.append(f"✅ ADDED: {line[2:].strip()}")
            
    # If the text is identical (rare for an AI rewrite)
    if not redline_output:
        return "No textual changes were made."
        
    return "\n".join(redline_output)