import os
import sys
import csv
import pandas as pd
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI
from src.logger import logger
from qdrant_client import QdrantClient
from langchain.schema import Document
from langchain.text_splitter import RecursiveCharacterTextSplitter

load_dotenv()


class MainUtils:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY")
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.qdrant_key = os.getenv("QDRANT_API_KEY")
        self.qdrant_url = os.getenv("QDRANT_URL")
        self.chunk_size = 500
        self.chunk_overlap = 100

    def invoke_llm(self):
        try:
            llm = ChatGroq(
                model="llama-3.1-8b-instant",
                temperature=0.3,
                api_key=self.api_key
            )
            logger.info("LLM established successfully.")
            return llm
        except Exception as e:
            logger.error(f"Failed to invoke ChatGroq LLM: {e}")
            raise
    
    def invoke_retriever_llm(self):
        try:
            llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.1, openai_api_key=self.openai_api_key)
            logger.info("Retriever LLM established successfully.")
            return llm
        except Exception as e:
            logger.error(f"Failed to invoke Retriever ChatGroq LLM: {e}")
            raise

    def initiate_qdrant_client(self):
        try:
            client = QdrantClient(url=self.qdrant_url, api_key=self.qdrant_key)
            logger.info("Qdrant client established successfully.")
            return client
        except Exception as e:
            logger.error(f"Failed to initiate Qdrant client: {e}")
            raise


class CSVLoaderUtils:
    def __init__(self, chunk_size: int = 500, chunk_overlap: int = 100):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

        max_field_size = sys.maxsize
        while True:
            try:
                csv.field_size_limit(max_field_size)
                break
            except OverflowError:
                max_field_size = int(max_field_size / 10)

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size, chunk_overlap=self.chunk_overlap
        )

    def load_csv_files(self, folder_path: str):
        all_docs = []

        for file in os.listdir(folder_path):
            if file.endswith(".csv"):
                file_path = os.path.join(folder_path, file)
                logger.info(f"Loading CSV: {file_path}")

                try:
                    df = pd.read_csv(file_path, encoding="utf-8", low_memory=False)
                except UnicodeDecodeError:
                    df = pd.read_csv(file_path, encoding="latin1", low_memory=False)

                for _, row in df.iterrows():
                    petition_text = str(row.get("Petition", ""))
                    judgement_text = str(row.get("Judgement", ""))

                    petition_chunks = self.splitter.split_text(petition_text)
                    judgement_chunks = self.splitter.split_text(judgement_text)

                    content = (
                        f"Petition: {petition_chunks}\n\n"
                        f"Judgement: {judgement_chunks}"
                    )

                    metadata = {
                        "Title": row.get("Title", ""),
                        "Judgement Date": row.get("Judgement Date", ""),
                        "Judicator": row.get("Judicator", ""),
                        "Author": row.get("Author", ""),
                        "Bench": row.get("Bench", ""),
                        "Cites": row.get("Cites", ""),
                        "Cited By": row.get("Cited By", ""),
                        "Equivalent Citations": row.get("Equivalent Citations", ""),
                        "Link": row.get("Link", "")
                    }
                    all_docs.append(Document(page_content=content, metadata=metadata))

        logger.info(f"Total documents created: {len(all_docs)}")
        return all_docs
    
    
