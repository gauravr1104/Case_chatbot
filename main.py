import sys
import csv
import os
from langchain_community.document_loaders import CSVLoader
from qdrant_client import QdrantClient
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from dotenv import load_dotenv
from qdrant_client.models import VectorParams, Distance

load_dotenv()

collection_name = "indiankanoon_cases"
qdrant_api_key = os.getenv("QDRANT_API_KEY")
qdrant_url = os.getenv("QDRANT_URL")

csv.field_size_limit(sys.maxsize)

def load_csv_files(folder_path):
    docs = []
    for file in os.listdir(folder_path):
        if file.endswith(".csv"):
            loader = CSVLoader(file_path=os.path.join(folder_path, file))
            docs.extend(loader.load())

    return docs

docs = load_csv_files("Data/")

embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

client = QdrantClient(url=qdrant_url, api_key=qdrant_api_key)

if not client.collection_exists(collection_name=collection_name):
    client.create_collection(
        collection_name=collection_name,
        vectors_config=VectorParams(size=384, distance=Distance.COSINE),
    )
vector_store = QdrantVectorStore(
    embedding=embeddings,
    collection_name=collection_name,
    client=client
)
#vector_store.add_documents(docs)

print(docs[0].metadata)