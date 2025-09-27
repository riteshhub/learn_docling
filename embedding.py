import itertools
from dotenv import load_dotenv
from extraction import DoclingLangchainProcessor
from vector_store import vector_db
from langchain.text_splitter import RecursiveCharacterTextSplitter
import warnings
warnings.filterwarnings("ignore")

load_dotenv()

class DoclingLangchainEmbedder(DoclingLangchainProcessor):
    def __init__(self, sources=None):
        self.sources = sources

    def embed_documents(self):
        extractor = DoclingLangchainProcessor(sources=self.sources)
        text_documents, table_documents, image_documents = extractor.process_documents()
        all_documents = list(itertools.chain(text_documents, table_documents, image_documents))
        # text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200, separators=["\n\n", "\n", " ", ""])
        # documents = text_splitter.split_documents(all_documents)
        ids = vector_db.add_documents(documents=all_documents)
        print(f"{len(ids)} documents added to the vector database")

if __name__ == "__main__":
    embedder = DoclingLangchainEmbedder(".data/AR_2020_WEB2.pdf")
    embedder.embed_documents()
    query = "What is the message from CEO?"
    for doc in vector_db.as_retriever().invoke(query):
        print(doc)
        print("=" * 80)
