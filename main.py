from fastapi import FastAPI
from pydantic import BaseModel
import uvicorn
from src.components.document_loader import pdfLoaderConstants
from src.components.data_retriever import DataRetriever
from src.components.response_generator import ResponseGenerator
from src.logger import logger

app = FastAPI()

chat_history = []


class QueryModel(BaseModel):
    query: str


@app.post("/query")
async def get_answer(query: QueryModel):
    try:
        chat_history=[]
        chat_history.append({"role": "user", "content": query.query})
        loader_component = pdfLoaderConstants()

        loader_component.setup_qdrant()
        base_retriever = loader_component.vectorstore.as_retriever(search_kwargs={"k": 5})

        retriever_component = DataRetriever(base_retriever=base_retriever)

        retriever = retriever_component.setup_compression_retriever()

        docs = retriever.invoke(query.query)

        for doc in docs:
            print(doc.page_content)
            print(doc.metadata)
            print("------")

        logger.info(f"Retrieved {len(docs)} documents for query: {query.query}")

        response = ResponseGenerator()
        final_answer = response.generate_response(query=query.query, docs=docs)
        
        chat_history.append({"role": "assistant", "content": final_answer})

        print("\n=== Final Answer ===\n")
        print(final_answer)

        return {"answer": final_answer}

    except Exception as e:
        logger.error(f"Error in main pipeline: {e}")
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run(app, host="localhost", port=8000)
