
import json
from pathlib import Path

folder = Path("data/processed")

for filename in ["train.jsonl", "validation.jsonl", "test.jsonl"]:

    path = folder / filename
    count = 0

    with path.open("r", encoding="utf-8") as file:
        for line in file:
            record = json.loads(line)

            assert "call_id" in record
            assert "messages" in record
            assert len(record["messages"]) > 0

            for message in record["messages"]:
                assert message["speaker"] in ["agent", "customer"]
                assert isinstance(message["text"], str)

            count += 1

    print(f"{filename}: {count} valid records")

print("\nAll processed files passed basic validation!")
