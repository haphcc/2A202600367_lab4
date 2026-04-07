from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from tools import calculate_price, search_foods, search_restaurants


BASE_DIR = Path(__file__).resolve().parent
SYSTEM_PROMPT_PATH = BASE_DIR / "system_prompt.txt"


def load_system_prompt() -> str:
	if SYSTEM_PROMPT_PATH.exists():
		return SYSTEM_PROMPT_PATH.read_text(encoding="utf-8").strip()
	return "Bạn là trợ lý đồ ăn Hà Nội. Trả lời bằng tiếng Việt."


@tool("search_foods_tool")
def search_foods_tool(food_keyword: str) -> str:
	"""Tìm món ăn theo từ khóa."""
	return search_foods(food_keyword)


@tool("search_restaurants_tool")
def search_restaurants_tool(district: str) -> str:
	"""Tìm quán ăn theo quận."""
	return search_restaurants(district)


@tool("calculate_price_tool")
def calculate_price_tool(district: str, people: int) -> str:
	"""Ước tính tổng chi phí theo quận và số người."""
	return calculate_price(district, people)


TOOLS = [search_foods_tool, search_restaurants_tool, calculate_price_tool]


def build_graph():
	load_dotenv()
	llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
	llm_with_tools = llm.bind_tools(TOOLS)
	system_prompt = load_system_prompt()

	def assistant(state: MessagesState):
		response = llm_with_tools.invoke([SystemMessage(content=system_prompt)] + state["messages"])
		return {"messages": [response]}

	def route_tools(state: MessagesState) -> Literal["tools", "__end__"]:
		last_message = state["messages"][-1]
		if isinstance(last_message, AIMessage) and last_message.tool_calls:
			return "tools"
		return END

	graph_builder = StateGraph(MessagesState)
	graph_builder.add_node("assistant", assistant)
	graph_builder.add_node("tools", ToolNode(TOOLS))

	graph_builder.add_edge(START, "assistant")
	graph_builder.add_conditional_edges("assistant", route_tools)
	graph_builder.add_edge("tools", "assistant")

	return graph_builder.compile()


if __name__ == "__main__":
	from langchain_core.messages import HumanMessage

	app = build_graph()
	print("Food Assistant is running. Type 'exit' to quit.")

	while True:
		user_input = input("You: ").strip()
		if user_input.lower() in {"exit", "quit"}:
			break

		result = app.invoke({"messages": [HumanMessage(content=user_input)]})
		print("Assistant:", result["messages"][-1].content)
