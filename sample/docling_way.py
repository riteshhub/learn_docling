import os
import json
import warnings
from docling.document_converter import DocumentConverter

warnings.filterwarnings("ignore", category=UserWarning, message=".*pin_memory.*")

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "true"
converter = DocumentConverter()

result = converter.convert(".data/document.pdf")

document = result.document

markdown_output = document.export_to_markdown()
json_output = document.export_to_dict()

# write to files
with open("extraction/output/docling_output.md", "w", encoding="utf-8") as md_file:
    md_file.write(markdown_output)

with open("extraction/output/docling_output.json", "w", encoding="utf-8") as json_file:
    json.dump(json_output, json_file, indent=4)
