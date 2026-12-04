from dotenv import load_dotenv
import os

from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI

load_dotenv()

def main():
    print("Hello from langchain-eden-marco!")

    information = """
    """

    summary_template = """
    """

    summary_prompt_template = PromptTemplate(
        input_variables=["information"],
        template=summary_template
    )

    llm = ChatOpenAI(temperature=0, model='gpt-5.4-mini')

    chain = summary_prompt_template | llm
    response: Runnable = chain.invoke(
        input = {
            "information": information
        }
    )

    print(response.content)

if __name__ == "__main__":
    main()
