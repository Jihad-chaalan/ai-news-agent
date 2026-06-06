# src/agent.py
import os
from typing import TypedDict, List, Dict, Any
from dotenv import load_dotenv
from langgraph.graph import StateGraph, END
from src.utils.news_search import search_ai_news
from src.utils.summarizer import summarize_news
from src.utils.notion import send_to_notion

load_dotenv()

# ========== 1. Define State ==========
class AgentState(TypedDict):
    query: str
    articles: List[Dict[str, str]]
    summary: str
    notion_page_id: str
    steps: List[str]     
    error: str

# ========== 2. Node Functions ==========
def search_node(state: AgentState) -> AgentState:
    """Node that calls the search tool."""
    try:
        articles = search_ai_news(state["query"])
        state["articles"] = articles
        state["steps"].append(f"🔍 Found {len(articles)} articles")
    except Exception as e:
        state["error"] = str(e)
        state["steps"].append(f"❌ Search failed: {e}")
    return state

def summarize_node(state: AgentState) -> AgentState:
    """Node that calls the summarization tool."""
    if state.get("error") or not state.get("articles"):
        return state
    try:
        summary = summarize_news(state["articles"])
        state["summary"] = summary
        state["steps"].append("✍️ Summary generated")
    except Exception as e:
        state["error"] = str(e)
        state["steps"].append(f"❌ Summarization failed: {e}")
    return state

def webhook_node(state: AgentState) -> AgentState:
    """Node that calls the Notion webhook (or Telegram)."""
    if state.get("error") or not state.get("summary"):
        return state
    try:
        page_id = send_to_notion(state["summary"], state["articles"])
        state["notion_page_id"] = page_id
        state["steps"].append(f"📤 Saved to Notion (ID: {page_id[:8]}...)")
    except Exception as e:
        state["error"] = str(e)
        state["steps"].append(f"❌ Webhook failed: {e}")
    return state

# ========== 3. Build and Compile Graph ==========
def create_agent():
    """Return a compiled LangGraph agent."""
    graph = StateGraph(AgentState)

    # Add nodes
    graph.add_node("search", search_node)
    graph.add_node("summarize", summarize_node)
    graph.add_node("webhook", webhook_node)

    # Add edges – deterministic linear flow
    graph.set_entry_point("search")
    graph.add_edge("search", "summarize")
    graph.add_edge("summarize", "webhook")
    graph.add_edge("webhook", END)

    return graph.compile()

# ========== 4. Run a test directly ==========
# if __name__ == "__main__":
#     agent = create_agent()
#     initial_state = {
#         "query": "latest AI breakthroughs",
#         "articles": [],
#         "summary": "",
#         "notion_page_id": "",
#         "steps": [],
#         "error": ""
#     }
#     result = agent.invoke(initial_state)
#     print("\n".join(result["steps"]))
#     if result.get("error"):
#         print(f"\n❌ Error: {result['error']}")
#     else:
#         print(f"\n✅ Summary:\n{result['summary'][:300]}...")
