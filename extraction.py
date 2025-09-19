import os
import base64
import io
import itertools
import PIL.Image
import PIL.ImageOps
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling_core.transforms.chunker.hybrid_chunker import HybridChunker
from docling_core.types.doc.document import TableItem
from docling_core.types.doc.labels import DocItemLabel
from docling_core.types.doc.document import RefItem
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from dotenv import load_dotenv
from llm import llm_model

IMAGE_RESOLUTION_SCALE = 2.0

class DoclingLangchainProcessor:
    def __init__(self, sources=None):
        load_dotenv()
        os.environ["HF_HOME"] = ".hf_cache"
        os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "true"

        pdf_pipeline_options = PdfPipelineOptions(
            images_scale=IMAGE_RESOLUTION_SCALE,
            generate_picture_images=True,
        )
        format_options = {
            InputFormat.PDF: PdfFormatOption(pipeline_options=pdf_pipeline_options),
        }
        self.converter = DocumentConverter(format_options=format_options)
        self.sources = sources
        self.conversions = { source: self.converter.convert(source=source).document for source in self.sources }
        self.texts = []
        self.tables = []
        self.pictures = []

    def encode_image(self, image: PIL.Image.Image, format: str = "png") -> str:
        image = PIL.ImageOps.exif_transpose(image) or image
        image = image.convert("RGB")
        buffer = io.BytesIO()
        image.save(buffer, format)
        encoding = base64.b64encode(buffer.getvalue()).decode("utf-8")
        uri = f"data:image/{format};base64,{encoding}"
        return uri

    def process_texts(self) -> list[Document]:
        texts=[]
        doc_id = 0
        for source, docling_document in self.conversions.items():
            for chunk in HybridChunker().chunk(docling_document):
                items = chunk.meta.doc_items
                if len(items) == 1 and isinstance(items[0], TableItem):
                    continue # we will process tables later
                refs = " ".join(map(lambda item: item.get_ref().cref, items))
                text = chunk.text
                document = Document(
                    page_content=text,
                    metadata={
                        "doc_id": (doc_id:=doc_id+1),
                        "source": source,
                        "ref": refs,
                    },
                )
                texts.append(document)
        print(f"{len(texts)} text document chunks created")
        return self.texts

    def process_tables(self) -> list[Document]:
        doc_id = len(self.texts)
        for source, docling_document in self.conversions.items():
            for table in docling_document.tables:
                if table.label in [DocItemLabel.TABLE]:
                    ref = table.get_ref().cref
                    text = table.export_to_markdown(doc=docling_document)
                    document = Document(
                        page_content=text,
                        metadata={
                            "doc_id": (doc_id:=doc_id+1),
                            "source": source,
                            "ref": ref
                        },
                    )
                    self.tables.append(document)
        print(f"{len(self.tables)} table documents created")
        return self.tables

    def process_pictures(self) -> list[Document]:
        doc_id = len(self.texts) + len(self.tables)
        for source, docling_document in self.conversions.items():
            for picture in docling_document.pictures:
                ref = picture.get_ref().cref
                image = picture.get_image(docling_document)
                if image:
                    prompt = HumanMessage(
                        content=[
                            {"type": "text", "text": "Describe the image"},
                            {"type": "image_url", "image_url": {"url": self.encode_image(image)}},
                        ]
                    )
                    text = llm_model.invoke([prompt]).content
                    document = Document(
                        page_content=text,
                        metadata={
                            "doc_id": (doc_id:=doc_id+1),
                            "source": source,
                            "ref": ref,
                        },
                    )
                    self.pictures.append(document)
        print(f"{len(self.pictures)} image descriptions created")
        return self.pictures

    def display_documents(self):
        for document in itertools.chain(self.texts, self.tables):
            print(f"Document ID: {document.metadata['doc_id']}")
            print(f"Source: {document.metadata['source']}")
            print(f"Content:\n{document.page_content}")
            print("=" * 80) # Separator for clarity

        for document in self.pictures:
            print(f"Document ID: {document.metadata['doc_id']}")
            source = document.metadata['source']
            print(f"Source: {source}")
            print(f"Content:\n{document.page_content}")
            docling_document = self.conversions[source]
            ref = document.metadata['ref']
            picture = RefItem(cref=ref).resolve(docling_document)
            image = picture.get_image(docling_document)
            print("Image:")
            display(image)
            print("=" * 80)

if __name__ == "__main__":
    processor = DoclingLangchainProcessor(sources=[".data/document.pdf"])
    processor.process_texts()
    processor.process_tables()
    processor.process_pictures()
    processor.display_documents()
