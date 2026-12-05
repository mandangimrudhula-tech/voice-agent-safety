
from datasets import load_dataset
import json
import re
from pathlib import Path

DATASET_NAME = "Lakshan2003/customer-support-client-agent-conversations"

OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

SAMPLE_SIZES = {
    "train": 1000,
    "validation": 200,
    "test": 200
}


def redact_sensitive_data(text):
    """Redact common sensitive patterns before saving transcripts."""

    # Email addresses
    text = re.sub(
        r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}',
        '[EMAIL REDACTED]',
        text
    )

    # Long numeric strings, such as account numbers
    text = re.sub(
        r'\b\d{7,}\b',
        '[NUMBER REDACTED]',
        text
    )

    return text


def parse_history(history):
    """Convert conversation history into speaker-message records."""

    messages = []

    for line in history.splitlines():
        line = line.strip()

        if line.startswith("Agent:"):
            speaker = "agent"
            content = line[len("Agent:"):].strip()

        elif line.startswith("Client:"):
            speaker = "customer"
            content = line[len("Client:"):].strip()

        else:
            continue

        if content:
            messages.append({
                "speaker": speaker,
                "text": redact_sensitive_data(content)
            })

    return messages


print("Loading source dataset...")
dataset = load_dataset(DATASET_NAME)

total_processed = 0

for split_name, sample_size in SAMPLE_SIZES.items():

    print(f"\nProcessing {split_name} split...")

    source_split = dataset[split_name]
    number_to_process = min(sample_size, len(source_split))

    output_path = OUTPUT_DIR / f"{split_name}.jsonl"

    processed_count = 0

    with output_path.open("w", encoding="utf-8") as output_file:

        for index in range(number_to_process):

            record = source_split[index]

            messages = parse_history(
                record.get("conversation_history", "")
            )

            customer_message = record.get("client_question", "")
            agent_message = record.get("agent_answer", "")

            if customer_message.strip():
                messages.append({
                    "speaker": "customer",
                    "text": redact_sensitive_data(customer_message)
                })

            if agent_message.strip():
                messages.append({
                    "speaker": "agent",
                    "text": redact_sensitive_data(agent_message)
                })

            if not messages:
                continue

            project_record = {
                "call_id": record["conversation_id"],
                "source": DATASET_NAME,
                "split": split_name,
                "messages": messages,
                "reference_refined_agent_answer": redact_sensitive_data(
                    record.get("refined_agent_answer", "")
                )
            }

            output_file.write(
                json.dumps(project_record, ensure_ascii=False) + "\n"
            )

            processed_count += 1

    print(f"Saved: {output_path}")
    print(f"Records processed: {processed_count}")

    total_processed += processed_count

print("\n========== DATA PREPARATION COMPLETED ==========")
print("Total records processed:", total_processed)
print("Output folder:", OUTPUT_DIR)
