from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.messages import HumanMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from tavily import TavilyClient
from langchain_tavily import TavilySearch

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

llm = ChatOpenAI(model="gpt-5.4-mini")
tools = [TavilySearch()]
agent = create_agent(
    model=llm,
    tools=tools
)

def main():
    result = agent.invoke(
        {
            "messages": HumanMessage(
                content="Znajdź mi oferty pracy na ai engineera z javą, zdalne lub hybryda z warszawy. "
                        "dla kazdej podaj link, nazwe firmy i liste technologii. jak jest to podaj stawke.")
        }
    )

    print(result["messages"][-1].content)

if __name__ == "__main__":
    main()
