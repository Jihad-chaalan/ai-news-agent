from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()
# Initialize Groq LLM
llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile",  
    temperature=0.3
)

def summarize_news(articles: list) -> str:
    """Generate a concise summary from a list of news articles."""
    if not articles:
        return "No articles found to summarize."
    
    
    prompt = "You are an AI news summarizer. Given these recent AI news headlines and snippets, produce a clear, concise summary (3-5 bullet points) with key takeaways and include the source URLs.\n\n"
    for i, article in enumerate(articles, 1):
        prompt += f"{i}. **{article['title']}**\n   Snippet: {article['snippet'][:300]}\n   URL: {article['url']}\n\n"
    prompt += "Now provide your summary in markdown bullet points:"
    
    response = llm.invoke(prompt)
    return response.content

