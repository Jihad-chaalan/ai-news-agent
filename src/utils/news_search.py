# ==================== TOOL 1: TAVILY SEARCH ====================
import os
from typing import List, Dict, Any
from dotenv import load_dotenv
from tavily import TavilyClient
from langchain.tools import tool

load_dotenv()

tavily_client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

# @tool
def search_ai_news(query: str = "latest artificial intelligence news") -> List[Dict[str, str]]:
    """
    Search for recent AI news articles using Tavily API.
    Returns a list of dictionaries with title, url, and content snippet.
    """
    try:
        # Call Tavily search
        response = tavily_client.search(
            query=query,
            search_depth="basic",  
            max_results=5,         
            include_answer=False,   
            include_raw_content=False  
        )
        
        # Extract relevant fields
        articles = []
        for result in response.get("results", []):
            articles.append({
                "title": result.get("title", "No title"),
                "url": result.get("url", ""),
                "snippet": result.get("content", "No snippet available")
            })
        
        return articles
    
    except Exception as e:
        # Return empty list with error info (will be caught in agent)
        print(f"Tavily search error: {e}")
        return []