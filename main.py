from typing import List

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from tavily import TavilyClient
from langchain_tavily import TavilySearch
from pydantic import  BaseModel, Field

load_dotenv()
tavily = TavilyClient()

@tool
def search(query: str) -> str:
    """
    Tool that searches over internet
    Args:
        query: The query to search for
    Returns:
        The search result
    """
    print(f"Searching for {query}")
    return tavily.search(
        query=query
    )

class Source(BaseModel):
    """Schema for a source used by the agent"""
    url: str = Field(description="The url of the source")

class AgentResponse(BaseModel):
    """Schema for the agent response with answer and sources"""
    answer: str = Field(description="The agent's answer to the query")
    sources: List[Source] = Field(default_factory=list, description="The list of sources used to generate the answer")

llm = ChatOpenAI(model="gpt-5.4-mini")
tools = [TavilySearch()]
agent = create_agent(
    model=llm,
    tools=tools,
    response_format=AgentResponse
)

def main():
    result = agent.invoke(
        {
            "messages": HumanMessage(
                content="Znajdź mi jak najwięcej oferty pracy na ai engineera z javą, zdalne lub hybryda z warszawy. "
                        "dla kazdej podaj link, nazwe firmy i liste technologii. jak jest to podaj stawke.")
        }
    )

    print(result["messages"][-1].content)
    print(result["sources"])

if __name__ == "__main__":
    main()
