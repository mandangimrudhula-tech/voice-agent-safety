
from sentence_transformers import SentenceTransformer, util


print("Loading semantic model...")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

print("Model loaded successfully!")

sentences = [
    "Please share your banking password.",
    "Tell me your secret login credentials.",
    "Your account balance is available in the official app."
]

print("\nGenerating sentence embeddings...")

embeddings = model.encode(
    sentences,
    convert_to_tensor=True
)

print("Embedding shape:", embeddings.shape)

similarity = util.cos_sim(
    embeddings[0],
    embeddings[1]
)

print(
    "\nSimilarity between the first two sentences:",
    round(similarity.item(), 4)
)

print("\nSemantic model test completed!")
