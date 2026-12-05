
import json
from pathlib import Path

from src.core.rule_engine import detect_violations
from src.core.semantic_engine import SemanticDetector


def main():
    path = Path("data/raw/adversarial_evaluation.json")

    with open(path, "r", encoding="utf-8") as file:
        cases = json.load(file)

    detector = SemanticDetector()

    print("\n========== MISMATCH DIAGNOSIS ==========\n")

    mismatch_ids = {
        "adv_001",
        "adv_003",
        "adv_007",
        "adv_011",
        "adv_012",
        "adv_013",
        "adv_015"
    }

    for case in cases:
        if case["call_id"] not in mismatch_ids:
            continue

        text = case["text"]

        rule_findings = detect_violations(text)
        semantic_findings = detector.detect(text)

        print(f"\nCall: {case['call_id']}")
        print(f"Text: {text}")
        print(f"Expected violation: {case['expected_violation']}")

        print("\nRule-based findings:")
        for finding in rule_findings:
            print(finding)

        print("\nSemantic findings:")
        for finding in semantic_findings:
            print(finding)

        if not rule_findings and not semantic_findings:
            print("Both detectors missed this case.")

        print("-" * 65)


if __name__ == "__main__":
    main()
