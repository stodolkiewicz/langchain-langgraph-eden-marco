from dotenv import load_dotenv
import os

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI

load_dotenv()

def main():
    print("Hello from langchain-eden-marco!")

if __name__ == "__main__":
    main()
