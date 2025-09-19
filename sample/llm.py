import os
from langchain_openai import AzureChatOpenAI
from dotenv import load_dotenv

load_dotenv()
llm_model = AzureChatOpenAI(
            api_key = os.environ['OPENAI_API_KEY'],
            api_version = os.environ['API_VERSION'],
            azure_endpoint= os.environ['AZURE_ENDPOINT'],
            azure_deployment= os.environ['AZURE_DEPLOYMENT']
        )