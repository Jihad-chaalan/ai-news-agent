# AI News Agent

An AI agent that searches for latest AI news using Tavily, summarizes with Groq (Llama 3.3), saves to Notion, and shows step-by-step timeline with Gradio.

## Features

- 🔍 **Search** – Tavily API for fresh AI news
- ✍️ **Summarize** – Groq LLM (fast, free tier)
- 📤 **Webhook** – Saves to Notion database (isolated subprocess to avoid SSL hangs on Windows)
- 📊 **Timeline** – Gradio UI shows each step
- 🧠 **LangGraph** – Deterministic pipeline (search → summarize → webhook)

![alt text](image.png)

![alt text](image-1.png)
