import asyncio
from src.logger import logger  
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from src.utils.utilities import MainUtils , CSVLoaderUtils
from langchain_qdrant import QdrantVectorStore
from qdrant_client.models import VectorParams, Distance

class pdfLoaderConstants:
    def __init__(self, collection_name="indiankanoon_cases", pdf_path="Data/"):
        self.utils = MainUtils()
        self.csv_loader = CSVLoaderUtils()
        self.embedding_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.pdf_path = pdf_path
        self.collection_name = collection_name
        self.qdrant_client = None
        self.vectorstore = None

    def setup_qdrant(self):
        self.qdrant_client = self.utils.initiate_qdrant_client()
        self.vectorstore = self.create_qdrant_vectorstore()

    def create_qdrant_vectorstore(self, collection_name="indiankanoon_cases"):
        try:
            if not self.qdrant_client.collection_exists(collection_name=collection_name):
                self.qdrant_client.create_collection(
                    collection_name=collection_name,
                    vectors_config=VectorParams(size=384, distance=Distance.COSINE)
                )
                logger.info("Qdrant collection created successfully.")
            else:
                logger.info("Qdrant collection already exists.")
            
            vectorstore = QdrantVectorStore(
                client=self.qdrant_client,
                collection_name=collection_name,
                embedding=self.embedding_model
            )
            return vectorstore
        except Exception as e:
            logger.error(f"Failed to initiate Qdrant client: {e}")
            raise

    async def add_data_to_vectorstore(self):
        try:
            if self.vectorstore is None:
                self.setup_qdrant()
            
            docs = self.csv_loader.load_csv_files(self.pdf_path)
            logger.info(f"Total documents to add: {len(docs)}")

            batch_size = 500
            total_batches = (len(docs) + batch_size - 1) // batch_size

            for i in range(0, len(docs), batch_size):
                batch = docs[i:i + batch_size]
                self.vectorstore.add_documents(batch)
                logger.info(f"Added batch {(i // batch_size) + 1} of {total_batches} ({len(batch)} documents)")

                if i + batch_size < len(docs):
                    logger.info("Waiting 10 seconds before uploading the next batch...")
                    await asyncio.sleep(10)

            logger.info(f"Successfully added all {len(docs)} documents to vectorstore '{self.collection_name}' in batches.")

        except Exception as e:
            logger.error(f"Failed to add documents to vectorstore: {e}")
            raise



async def main():
    loader = pdfLoaderConstants(collection_name="indiankanoon_cases", pdf_path="Data/")
    await loader.add_data_to_vectorstore()

if __name__ == "__main__":
    asyncio.run(main())
