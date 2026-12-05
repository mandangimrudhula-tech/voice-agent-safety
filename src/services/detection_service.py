
from src.core.preprocessing import preprocess_call
from src.core.rule_engine import detect_violations


def analyze_call(call: dict) -> dict:
    """
    Preprocess a voice-agent call and detect rule-based violations.
    """

    # Step 1: Clean and validate the call
    processed_call = preprocess_call(call)

    # Step 2: Extract the agent's responses
    agent_text = processed_call["agent_text"]

    # Step 3: Detect violations
    findings = detect_violations(agent_text)

    # Step 4: Prepare the result
    status = "flagged" if findings else "no_rule_match"

    return {
        "call_id": processed_call["call_id"],
        "agent_id": processed_call["agent_id"],
        "status": status,
        "total_violations": len(findings),
        "findings": findings,
        "review_required": bool(findings)
    }
