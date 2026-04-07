import os

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI


load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise ValueError("OPENAI_API_KEY is missing. Please set it in .env")

llm = ChatOpenAI(model="gpt-4o-mini")
print(llm.invoke("Xin chao?").content)
