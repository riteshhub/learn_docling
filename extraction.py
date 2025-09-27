import os
import base64
import io
import itertools
import PIL.Image
import PIL.ImageOps
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.datamodel.base_models import InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling_core.types.doc import PictureItem, TableItem, TextItem
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage
from langchain.text_splitter import RecursiveCharacterTextSplitter
from dotenv import load_dotenv
from llm import llm_model
import warnings
warnings.filterwarnings("ignore")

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
        self.conv_res = self.converter.convert(source=self.sources)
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

    def process_documents(self):
        doc_id = 0
        for element, _level in self.conv_res.document.iterate_items():
            if isinstance(element, TextItem):
                print(f"element: {element}")
                print(f"level: {_level}")
                text = element.text
                if text.strip():
                    document = Document(
                        page_content=text,
                        metadata={
                            "doc_id": (doc_id:=doc_id+1),
                            "source": self.sources,
                            "ref": element.get_ref().cref,
                        },
                    )
                    self.texts.append(document)

            # if isinstance(element, TableItem):
            #     text = element.export_to_markdown(doc=self.conv_res.document)
            #     document = Document(
            #         page_content=text,
            #         metadata={
            #             "doc_id": (doc_id:=doc_id+1),
            #             "source": self.sources,
            #             "ref": element.get_ref().cref,
            #         },
            #     )
            #     self.tables.append(document)

            # if isinstance(element, PictureItem):
            #     image = element.get_image(self.conv_res.document)
            #     if image:
            #         prompt = HumanMessage(
            #             content=[
            #                 {"type": "text", "text": "Describe the image"},
            #                 {"type": "image_url", "image_url": {"url": self.encode_image(image)}},
            #             ]
            #         )
            #         text = llm_model.invoke([prompt]).content
            #         document = Document(
            #             page_content=text,
            #             metadata={
            #                 "doc_id": (doc_id:=doc_id+1),
            #                 "source": self.sources,
            #                 "ref": element.get_ref().cref,
            #             },
            #         )
            #         self.pictures.append(document)
        return self.texts, self.tables, self.pictures

    def display_documents(self):
        for doc in itertools.chain(self.texts, self.tables, self.pictures):
            print(f"Document ID: {doc.metadata['doc_id']}")
            print(f"Source: {doc.metadata['source']}")
            print(f"Ref: {doc.metadata['ref']}")
            print(f"Content: {doc.page_content[:100]}...\n")

if __name__ == "__main__":
    processor = DoclingLangchainProcessor(sources=".data/21583473018.pdf")
    processor.process_documents()
    # processor.display_documents()
