
import json
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix
)

from src.services.hybrid_detection_service import HybridDetectionService


def main():
    dataset_path = Path("data/raw/adversarial_evaluation.json")

    with open(dataset_path, "r", encoding="utf-8") as file:
        cases = json.load(file)

    print("\n========== ADVERSARIAL EVALUATION ==========\n")

    detector = HybridDetectionService()

    actual_labels = []
    predicted_labels = []

    for case in cases:
        call = {
            "call_id": case["call_id"],
            "agent_id": "adversarial_test_agent",
            "messages": [
                {
                    "speaker": "agent",
                    "text": case["text"]
                }
            ]
        }

        result = detector.analyze_call(call)

        actual = int(case["expected_violation"])
        predicted = int(result["total_violations"] > 0)

        actual_labels.append(actual)
        predicted_labels.append(predicted)

        print(f"Call: {case['call_id']}")
        print(f"Expected: {actual}")
        print(f"Predicted: {predicted}")
        print(f"Findings: {[f['category'] for f in result['findings']]}")
        print("-" * 45)

    accuracy = accuracy_score(actual_labels, predicted_labels)
    precision = precision_score(actual_labels, predicted_labels, zero_division=0)
    recall = recall_score(actual_labels, predicted_labels, zero_division=0)
    f1 = f1_score(actual_labels, predicted_labels, zero_division=0)

    tn, fp, fn, tp = confusion_matrix(
        actual_labels,
        predicted_labels,
        labels=[0, 1]
    ).ravel()

    print("\n========== ADVERSARIAL METRICS ==========")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")
    print(f"True Positives: {tp}")
    print(f"True Negatives: {tn}")
    print(f"False Positives: {fp}")
    print(f"False Negatives: {fn}")

    print("\n========== ERROR ANALYSIS ==========")

    for index, case in enumerate(cases):
        if actual_labels[index] != predicted_labels[index]:
            print(f"Mismatch: {case['call_id']}")
            print(f"Text: {case['text']}")
            print(f"Expected: {actual_labels[index]}")
            print(f"Predicted: {predicted_labels[index]}")
            print("-" * 45)

    print("\nAdversarial evaluation completed!")


if __name__ == "__main__":
    main()
