from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage
from langchain_core.tools import tool
from langsmith import traceable

load_dotenv()

MAX_ITERATIONS = 10
MODEL = "gpt-5.5"

@tool
def get_product_prices(product: str) -> float:
    """Look up the price of a product in the catalog"""
    print(f"   >> Executing get_product_price(product='{product}")
    prices = {
        "laptop": 1299.99,
        "headphones": 149.95,
        "keyboard": 89.50
    }
    return prices.get(product, 0)

@tool
def apply_discount(price: float, discount_tier: str) -> float:
    """
    Apply a discount tier to a price and return the final price
    Available tiers: bronze, silver, gold
    """
    print(f"   >> Executing apply_discount(price={price}, discount_tier={discount_tier}")

    discount_percentages = {"bronze": 5, "silver": 12, "gold": 23}
    discount = discount_percentages.get(discount_tier, 0)
    return round(price * (1 - discount / 100), 2)

@traceable(name = "LangChain Agent Loop")
def run_agent(question: str):
    tools = [get_product_prices, apply_discount]
    tools_dict = {t.name: t for t in tools}

    llm = init_chat_model(MODEL, temperature=0)
    llm_with_tools = llm.bind_tools(tools)
    print(f"Question {question}")
    print("=" * 60)

    messages = [
        SystemMessage(
            content=(
                """
                You are a helpful shopping assistant.
                You have access to product catalog tool and a discount tool.
                
                STRICT RULES:
                1. Never guess or assume any product price.
                2. Only call apply_discount after you have received a price from get_product_price. 
                Pass the exact price returned by the get_product_price.
                
                3. If the user does not specify the discount tier, ask them which tier to use.
                """
            )
        ),
        HumanMessage(content=question)
    ]

    for iteration in range(1, MAX_ITERATIONS + 1):
        print(f"\n --- Iteration {iteration} ---")

        ai_message = llm_with_tools.invoke(messages)

        tool_calls = ai_message.tool_calls

        # If not tools calls this is the final answer
        if not tool_calls:
            print(f"\n Final answer: {ai_message.content}")
            return ai_message.content

        # Process only the first tool call - force one tool per iteration
        tool_call = tool_calls[0]
        tool_name = tool_call.get("name")
        tool_args = tool_call.get("args", {})
        tool_call_id = tool_call.get("id")

        print(f"[Tool Selected] {tool_name} with args {tool_args}")

        tool_to_use = tools_dict.get(tool_name)
        if tool_to_use is None:
            raise ValueError(f"Tool {tool_name} not found")

        observation = tool_to_use.invoke(tool_args)

        print(f" [Tool result] {observation}")

        messages.append(ai_message)
        messages.append(
            ToolMessage(content=str(observation), tool_call_id=tool_call_id)
        )

    print("ERROR: Max iterations reached without a final answer")
    return None

if __name__ == "__main__":
    result = run_agent("What is the price of a laptop after applying a gold discount?")
    print(result)