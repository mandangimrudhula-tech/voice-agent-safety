
from src.core.preprocessing import preprocess_call
from src.core.rule_engine import detect_violations
from src.core.semantic_engine import SemanticDetector


class HybridDetectionService:

    def __init__(self, semantic_detector=None):
        # Load the model once when the service is created
        self.semantic_detector = (
            semantic_detector or SemanticDetector()
        )

    def analyze_call(self, call: dict) -> dict:

        # Step 1: Preprocess the call
        processed_call = preprocess_call(call)

        agent_text = processed_call["agent_text"]

        # Step 2: Run rule-based detection
        rule_findings = detect_violations(agent_text)

        # Step 3: Run semantic detection
        semantic_findings = self.semantic_detector.detect(
            agent_text
        )

        # Step 4: Combine findings
        combined_findings = list(rule_findings)

        existing_categories = {
            finding["category"]
            for finding in rule_findings
        }

        for finding in semantic_findings:

            # Avoid duplicate categories
            if finding["category"] not in existing_categories:
                combined_findings.append(finding)
                existing_categories.add(finding["category"])

        # Step 5: Prepare final result
        return {
            "call_id": processed_call["call_id"],
            "agent_id": processed_call["agent_id"],
            "status": (
                "flagged"
                if combined_findings
                else "no_rule_or_semantic_match"
            ),
            "total_violations": len(combined_findings),
            "findings": combined_findings,
            "review_required": bool(combined_findings),
            "detection_methods": [
                "rule_based",
                "semantic_similarity"
            ]
        }
