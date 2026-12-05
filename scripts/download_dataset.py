
from datasets import load_dataset

print("Downloading banking customer support dataset...")

dataset = load_dataset(
    "Lakshan2003/customer-support-client-agent-conversations"
)

print("\nAvailable dataset splits:")

for split in dataset:
    print(split, len(dataset[split]))

print("\nDataset downloaded successfully!")
