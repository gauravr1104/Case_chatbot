from src.utils.utilities import MainUtils
from langchain.retrievers.document_compressors import LLMChainExtractor
from langchain.retrievers import ContextualCompressionRetriever
from src.logger import logger

class DataRetriever:
    def __init__(self, base_retriever):
        self.utils = MainUtils()
        self.llm = self.utils.invoke_retriever_llm()
        self.extractor = LLMChainExtractor.from_llm(llm=self.llm)
        self.compression_retriever = None
        self.base_retriever = base_retriever

    def setup_compression_retriever(self):
        try:
            self.compression_retriever = ContextualCompressionRetriever(
                base_compressor=self.extractor,
                base_retriever=self.base_retriever
            )
            logger.info("ContextualCompressionRetriever set up successfully.")
            return self.compression_retriever

        except Exception as e:
            logger.error(f"Failed to set up ContextualCompressionRetriever: {e}")
            raise

    def retrieve_data(self, query):
        try:
            if self.compression_retriever is None:
                raise ValueError("Compression retriever is not set up. Call setup_compression_retriever first.")

            results = self.compression_retriever.get_relevant_documents(query)
            logger.info(f"Retrieved {len(results)} documents for the query.")
            return results

        except Exception as e:
            logger.error(f"Failed to retrieve data: {e}")
            raise
 