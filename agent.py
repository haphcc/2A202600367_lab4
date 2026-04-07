from pathlib import Path
import re
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import AIMessage, SystemMessage
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from tools import RESTAURANT_DB, calculate_price, format_price, search_foods, search_restaurants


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

	def rule_based_food_quote(user_text: str) -> str | None:
		"""Handle explicit food + people requests deterministically to avoid wrong totals."""
		text = user_text.lower()
		people_match = re.search(r"(\d+)\s*người", text)
		if not people_match:
			return None

		people = int(people_match.group(1))
		if people <= 0:
			return None

		matches = []
		user_tokens = set(re.findall(r"\w+", text))
		for district, restaurants in RESTAURANT_DB.items():
			for item in restaurants:
				food_name = item["Food"].lower()
				food_tokens = [t for t in re.findall(r"\w+", food_name) if len(t) >= 2]
				overlap = sum(1 for token in food_tokens if token in user_tokens)
				if food_name in text or overlap >= 2:
					matches.append((district, item, overlap))

		if not matches:
			return None

		# Keep stronger matches first and avoid duplicated food names.
		matches.sort(key=lambda x: x[2], reverse=True)
		deduped = []
		seen_foods = set()
		for district, item, _score in matches:
			food_key = item["Food"].lower()
			if food_key in seen_foods:
				continue
			seen_foods.add(food_key)
			deduped.append((district, item))

		budget = None
		budget_match = re.search(r"(\d[\d\.]*)\s*đ", text)
		if budget_match:
			budget = int(budget_match.group(1).replace(".", ""))

		if len(deduped) == 1:
			selected_district, selected = deduped[0]
			unit_price = selected["Price"]
			total = unit_price * people
			budget_note = ""
			if budget is not None and budget < total:
				budget_note = (
					f"\nLưu ý: ngân sách {format_price(budget)} chưa đủ cho {people} người. "
					f"Mức phù hợp là {format_price(total)}."
				)

			return (
				f"Món ăn: {selected['Food']}\n"
				f"Địa chỉ quán ăn: {selected['RestaurantName']}, Quận {selected_district}\n"
				f"Tổng chi phí ước tính cho {people} người: {format_price(total)}\n"
				f"Giải thích ngắn cách tính: {format_price(unit_price)} x {people} người = {format_price(total)}"
				f"{budget_note}"
			)

		lines = [f"Mình tìm thấy {len(deduped)} lựa chọn phù hợp:"]
		for idx, (district, item) in enumerate(deduped, start=1):
			unit_price = item["Price"]
			total = unit_price * people
			lines.append(f"{idx}. Món ăn: {item['Food']}")
			lines.append(f"   Địa chỉ quán ăn: {item['RestaurantName']}, Quận {district}")
			lines.append(f"   Tổng chi phí ước tính cho {people} người: {format_price(total)}")

			if budget is not None and budget < total:
				lines.append(
					f"   Lưu ý: ngân sách {format_price(budget)} chưa đủ cho lựa chọn này."
				)

		return "\n".join(lines)

	def assistant(state: MessagesState):
		last_message = state["messages"][-1]
		if hasattr(last_message, "content") and isinstance(last_message.content, str):
			deterministic_answer = rule_based_food_quote(last_message.content)
			if deterministic_answer:
				return {"messages": [AIMessage(content=deterministic_answer)]}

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
