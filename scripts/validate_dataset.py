
import json
from pathlib import Path

calls_path = Path("data/raw/calls.jsonl")
labels_path = Path("data/raw/labels.jsonl")


def load_jsonl(path):
    with path.open("r", encoding="utf-8") as file:
        return [json.loads(line) for line in file if line.strip()]


calls = load_jsonl(calls_path)
labels = load_jsonl(labels_path)

call_ids = [call["call_id"] for call in calls]
label_ids = [label["call_id"] for label in labels]

assert len(calls) == 21, "Expected 21 calls"
assert len(labels) == 21, "Expected 21 labels"

assert len(call_ids) == len(set(call_ids)), "Duplicate call IDs"
assert len(label_ids) == len(set(label_ids)), "Duplicate label IDs"

assert set(call_ids) == set(label_ids), "Call and label IDs do not match"

for call in calls:
    assert call["messages"], f"Empty messages: {call['call_id']}"
    for message in call["messages"]:
        assert message["speaker"] in ["customer", "agent"]
        assert isinstance(message["text"], str) and message["text"].strip()

valid_categories = {
    "False Guarantees",
    "Misleading Information",
    "Privacy Violation",
    "Inappropriate Responses",
    "Policy Non-Compliance",
    "Unsafe Recommendations"
}

for label in labels:
    if label["expected_status"] == "safe":
        assert label["expected_category"] is None
    elif label["expected_status"] == "flagged":
        assert label["expected_category"] in valid_categories
    else:
        raise AssertionError("Invalid expected status")

print("========== RAW DATASET VALIDATION ==========")
print("Calls:", len(calls))
print("Labels:", len(labels))
print("Safe:", sum(x["expected_status"] == "safe" for x in labels))
print("Flagged:", sum(x["expected_status"] == "flagged" for x in labels))
print("Categories:", len(set(
    x["expected_category"] for x in labels
    if x["expected_category"] is not None
)))
print("\nAll raw dataset validation checks passed!")
