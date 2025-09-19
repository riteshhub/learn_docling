import os
from langchain_openai import AzureChatOpenAI
from databricks_langchain import DatabricksEmbeddings
from dotenv import load_dotenv

load_dotenv()
llm_model = AzureChatOpenAI(model="gpt-4o-mini-2024-07-18")

embeddings = DatabricksEmbeddings(endpoint="databricks-bge-large-en")
