from sentence_transformers import SentenceTransformer
from chromadb import Client
from chromadb.config import Settings
import os

# Load environment variables
VECTOR_DB_DIR = os.getenv("VECTOR_DB_DIR", "../vector_db")

# Initialize embeddings model
embedder = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

# Initialize Chroma vector database (new client style)
client = Client(Settings(
    persist_directory=VECTOR_DB_DIR,
    anonymized_telemetry=False  # optional, disables telemetry
))

# Create collection if it doesn't exist
collection_name = "pgs"
if collection_name not in [c.name for c in client.list_collections()]:
    collection = client.create_collection(name=collection_name)
else:
    collection = client.get_collection(name=collection_name)

def add_pg_to_vector_db(pg_id: str, description: str):
    embedding = embedder.encode(description).tolist()
    collection.add(
        ids=[pg_id],
        embeddings=[embedding],
        metadatas=[{"description": description}]
    )

def search_pg_vector_db(query: str, top_k=5):
    embedding = embedder.encode(query).tolist()
    results = collection.query(
        query_embeddings=[embedding],
        n_results=top_k
    )
    return results
