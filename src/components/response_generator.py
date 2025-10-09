from src.constants.response_prompt import prompt, parser
from src.utils.utilities import MainUtils
from src.utils.response_converter import format_legal_answer
from src.logger import logger

class ResponseGenerator:
    def __init__(self):
        self.utils = MainUtils()
        self.llm = self.utils.invoke_llm()

    def generate_response(self, query, docs):
        try:
            chain = prompt | self.llm | parser
            result = chain.invoke({"query": query, "docs": docs})
            formatted = format_legal_answer(result)
            logger.info("Structured legal response generated successfully.")
            return formatted
        except Exception as e:
            logger.error(f"Response generation failed: {e}")
            raise