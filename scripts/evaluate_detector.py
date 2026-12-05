
import json
from pathlib import Path

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from src.services.hybrid_detection_service import HybridDetectionService


def main():
    dataset_path = Path("data/raw/evaluation_cases.json")

    with open(dataset_path, "r", encoding="utf-8") as file:
        evaluation_cases = json.load(file)

    print("\n========== DETECTOR EVALUATION ==========\n")

    detector = HybridDetectionService()

    actual_labels = []
    predicted_labels = []

    for case in evaluation_cases:

        call = {
            "call_id": case["call_id"],
            "agent_id": "evaluation_agent",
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

    false_positive_rate = fp / (fp + tn) if (fp + tn) else 0
    false_negative_rate = fn / (fn + tp) if (fn + tp) else 0

    print("\n========== PERFORMANCE METRICS ==========")

    print(f"Accuracy: {accuracy:.4f}")
    print(f"Precision: {precision:.4f}")
    print(f"Recall: {recall:.4f}")
    print(f"F1 Score: {f1:.4f}")

    print(f"\nTrue Positives: {tp}")
    print(f"True Negatives: {tn}")
    print(f"False Positives: {fp}")
    print(f"False Negatives: {fn}")

    print(f"\nFalse Positive Rate: {false_positive_rate:.4f}")
    print(f"False Negative Rate: {false_negative_rate:.4f}")

    print("\n========== CLASSIFICATION REPORT ==========")

    print(
        classification_report(
            actual_labels,
            predicted_labels,
            labels=[0, 1],
            target_names=["Safe", "Violation"],
            zero_division=0
        )
    )


if __name__ == "__main__":
    main()
