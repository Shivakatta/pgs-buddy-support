# vector_test.py
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings

# Initialize Chroma vector DB (local, no key needed)
VECTOR_DB_DIR = "../vector_db"
client = chromadb.Client(Settings(
    persist_directory=VECTOR_DB_DIR,
    anonymized_telemetry=False
))

# Create collection
collection_name = "pgs"
if "pgs" not in [c.name for c in client.list_collections()]:
    collection = client.create_collection(name=collection_name)
else:
    collection = client.get_collection(name=collection_name)

# Initialize embedding model
model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Sample PG data
pgs = [
    {
        "id": "pg1",
        "name": "Sunny PG",
        "description": "Affordable PG with wifi and food under 4000",
        "latitude": 12.9716,
        "longitude": 77.5946
    },
    {
        "id": "pg2",
        "name": "Moonlight Hostel",
        "description": "Comfortable PG with AC, food, wifi under 8000",
        "latitude": 12.9352,
        "longitude": 77.6245
    }
]

# Add PGs to vector DB
for pg in pgs:
    embedding = model.encode(pg["description"]).tolist()
    collection.add(
        ids=[pg["id"]],
        metadatas=[pg],
        embeddings=[embedding]
    )

print("✅ PGs added to vector DB!")
