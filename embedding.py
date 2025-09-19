import itertools
from dotenv import load_dotenv
from extraction import DoclingLangchainProcessor
from vector_store import vector_db

load_dotenv()

class DoclingLangchainEmbedder(DoclingLangchainProcessor):
    def __init__(self, sources=None):
        self.sources = sources

    def embed_documents(self):
        extractor = DoclingLangchainProcessor(sources=self.sources)
        text_documents = extractor.process_texts()
        table_documents = extractor.process_tables()
        image_documents = extractor.process_pictures()
        documents = list(itertools.chain(text_documents, table_documents, image_documents))
        ids = vector_db.add_documents(documents=documents)
        print(f"{len(ids)} documents added to the vector database")

if __name__ == "__main__":
    # embedder = DoclingLangchainEmbedder([".data/AR_2020_WEB2.pdf"])
    # embedder.embed_documents()
    query = "What is the message from CEO?"
    for doc in vector_db.as_retriever().invoke(query):
        print(doc)
        print("=" * 80) # Separator for clarity
