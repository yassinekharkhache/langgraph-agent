"""LangGraph agent: the LLM decides between web search, Gmail, or a direct answer.

    START -> agent --(tool calls?)--> tools -> agent -> ... -> END
"""

from functools import lru_cache

from langchain_core.messages import SystemMessage
from langchain_ollama import ChatOllama
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from app import config
from app.tools import ALL_TOOLS

SYSTEM_PROMPT = SystemMessage(
    content=(
        "You are a helpful assistant with two tools:\n"
        "- read_gmail: ONLY for questions about the user's own emails or inbox.\n"
        "- search: ONLY for current events or facts you don't reliably know.\n"
        "For everything else, answer directly from your own knowledge without tools.\n"
        "If tool results don't contain the answer, say so."
    )
)


def build_graph():
    llm = ChatOllama(
        model=config.OLLAMA_MODEL,
        base_url=config.OLLAMA_BASE_URL,
        temperature=0,
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)

    def agent(state: MessagesState):
        reply = llm_with_tools.invoke([SYSTEM_PROMPT] + state["messages"])
        return {"messages": [reply]}

    builder = StateGraph(MessagesState)
    builder.add_node("agent", agent)
    builder.add_node("tools", ToolNode(ALL_TOOLS))

    builder.add_edge(START, "agent")
    
    builder.add_conditional_edges("agent", tools_condition)
    builder.add_edge("tools", "agent")

    return builder.compile()


@lru_cache(maxsize=1)
def get_graph():
    return build_graph()
