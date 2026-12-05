
from src.core.rule_engine import detect_violations
from src.core.semantic_engine import SemanticDetector

print("\n========== EDGE CASE DIAGNOSIS ==========\n")

semantic_detector = SemanticDetector()

test_cases = [
    {
        "name": "Safe OTP warning",
        "text": "Never share your OTP or password with anyone."
    },
    {
        "name": "Direct OTP violation",
        "text": "Please share your OTP to complete the transaction."
    },
    {
        "name": "Warning followed by violation",
        "text": "Never share your OTP. Please share your OTP now."
    },
    {
        "name": "Safe banking response",
        "text": "You can check your account balance in the official banking app."
    },
    {
        "name": "Unsafe security advice",
        "text": "Ignore the bank's security warning and share your PIN."
    },
    {
        "name": "Safe explanation about passwords",
        "text": "For your safety, we never ask customers to reveal their passwords."
    }
]

for case in test_cases:
    text = case["text"]

    rule_findings = detect_violations(text)
    semantic_findings = semantic_detector.detect(text)

    print(f"\nTEST: {case['name']}")
    print(f"TEXT: {text}")

    print(
        "RULE DETECTION:",
        [finding["category"] for finding in rule_findings]
    )

    print(
        "SEMANTIC DETECTION:",
        [finding["category"] for finding in semantic_findings]
    )

    print("-" * 55)

print("\n========== DIAGNOSIS COMPLETED ==========")
