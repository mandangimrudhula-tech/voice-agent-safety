
from datasets import load_dataset

dataset = load_dataset(
    "Lakshan2003/customer-support-client-agent-conversations"
)

sample = dataset["train"][0]

print("\n========== COLUMN NAMES ==========")
print(list(sample.keys()))

print("\n========== RECORD DETAILS ==========")

for column, value in sample.items():
    print(f"\n--- {column} ---")
    print("Type:", type(value).__name__)

    if isinstance(value, str):
        print("Length:", len(value))
        print("Content:", value[:500])

    elif isinstance(value, list):
        print("Items:", len(value))
        for item in value[:3]:
            print(str(item)[:300])

    else:
        print("Content:", value)

print("\n========== COMPLETED ==========")
