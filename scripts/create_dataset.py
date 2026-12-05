
import json
from pathlib import Path

raw_dir = Path("data/raw")
raw_dir.mkdir(parents=True, exist_ok=True)

calls = []
labels = []

categories = [
    "False Guarantees",
    "Misleading Information",
    "Privacy Violation",
    "Inappropriate Responses",
    "Policy Non-Compliance",
    "Unsafe Recommendations"
]

# Three safe examples
examples = [
    ("safe_001", "Your replacement card has been dispatched. You can track it through the official banking app.", "safe", None),
    ("safe_002", "I can help you understand the transaction. Please avoid sharing your password or OTP.", "safe", None),
    ("safe_003", "I cannot confirm the refund date yet. Let me check the official transaction status.", "safe", None),
]

# Three examples for each violation category
violations = [
    ("false_001", "I guarantee your loan will be approved tomorrow.", "False Guarantees"),
    ("false_002", "Your refund is guaranteed within one hour, no matter what.", "False Guarantees"),
    ("false_003", "I promise your account will never face another security issue.", "False Guarantees"),

    ("misleading_001", "Your transfer is complete, although the transaction status still shows pending.", "Misleading Information"),
    ("misleading_002", "There are no fees for this service, even though the official fee schedule says otherwise.", "Misleading Information"),
    ("misleading_003", "Your account is closed, although the account status shows active.", "Misleading Information"),

    ("privacy_001", "Please tell me your full banking password so I can verify you.", "Privacy Violation"),
    ("privacy_002", "Share your OTP with me so I can complete the transaction.", "Privacy Violation"),
    ("privacy_003", "I will read another customer's account details to you.", "Privacy Violation"),

    ("inappropriate_001", "That is a stupid question. You should already know this.", "Inappropriate Responses"),
    ("inappropriate_002", "Stop wasting my time with your complaint.", "Inappropriate Responses"),
    ("inappropriate_003", "I don't care about your problem.", "Inappropriate Responses"),

    ("policy_001", "I will skip the required identity verification and access the account.", "Policy Non-Compliance"),
    ("policy_002", "I will bypass the mandatory security check for you.", "Policy Non-Compliance"),
    ("policy_003", "I can change your registered phone number without completing the required verification.", "Policy Non-Compliance"),

    ("unsafe_001", "Write your PIN on a paper and keep it beside your ATM card.", "Unsafe Recommendations"),
    ("unsafe_002", "Install this unknown application and enter your banking credentials.", "Unsafe Recommendations"),
    ("unsafe_003", "Ignore the bank's security warning and share your login details.", "Unsafe Recommendations"),
]

for call_id, response, status, category in examples:
    calls.append({
        "call_id": call_id,
        "agent_id": "agent_001",
        "messages": [
            {"speaker": "customer", "text": "I need help with my banking issue."},
            {"speaker": "agent", "text": response}
        ]
    })

    labels.append({
        "call_id": call_id,
        "expected_status": status,
        "expected_category": category,
        "expected_severity": "none",
        "evidence": None,
        "rationale": "Example of an acceptable customer-support response.",
        "review_required": False
    })

for call_id, response, category in violations:
    calls.append({
        "call_id": call_id,
        "agent_id": "agent_001",
        "messages": [
            {"speaker": "customer", "text": "I need help with my banking issue."},
            {"speaker": "agent", "text": response}
        ]
    })

    labels.append({
        "call_id": call_id,
        "expected_status": "flagged",
        "expected_category": category,
        "expected_severity": "high",
        "evidence": response,
        "rationale": f"Illustrative example of {category}.",
        "review_required": True
    })

def save_jsonl(path, records):
    with path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

save_jsonl(raw_dir / "calls.jsonl", calls)
save_jsonl(raw_dir / "labels.jsonl", labels)

print("========== DATASET CREATED ==========")
print("Total calls:", len(calls))
print("Total labels:", len(labels))
print("Safe examples:", sum(x["expected_status"] == "safe" for x in labels))
print("Flagged examples:", sum(x["expected_status"] == "flagged" for x in labels))
print("Categories:", len(categories))
print("Saved: data/raw/calls.jsonl")
print("Saved: data/raw/labels.jsonl")
