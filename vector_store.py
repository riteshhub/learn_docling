from langchain_chroma import Chroma
from llm import embeddings


vector_db = Chroma(
    embedding_function=embeddings,
    collection_name="my_collection",
    persist_directory="./chroma_db"
)