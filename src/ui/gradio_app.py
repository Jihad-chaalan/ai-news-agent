# src/ui/gradio_app.py
import sys
import os
# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import gradio as gr
from src.agent import create_agent

# Default query – change if you want a different topic
DEFAULT_QUERY = "latest AI breakthroughs"

# Initialize agent once
agent = create_agent()

def run_agent():
    """Run the agent with the default query and return summary + timeline."""
    initial_state = {
        "query": DEFAULT_QUERY,
        "articles": [],
        "summary": "",
        "notion_page_id": "",
        "steps": [],
        "error": ""
    }
    final_state = agent.invoke(initial_state)
    
    # Build timeline markdown
    timeline_md = "### 📋 Agent Timeline\n"
    for step in final_state.get("steps", []):
        timeline_md += f"- {step}\n"
    if not final_state.get("steps"):
        timeline_md += "*No steps recorded*"
    
    # Build result text
    if final_state.get("error"):
        result_text = f"❌ **Error:** {final_state['error']}"
    else:
        result_text = f"✅ **AI News Summary**\n\n{final_state['summary']}`"
    
    return result_text, timeline_md

def create_ui():
    with gr.Blocks(title="AI News Agent", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 📰 AI News Agent")
        gr.Markdown("Get the latest AI news, summarized by Groq, and saved to Notion.")
        
        # Button to trigger the agent
        btn = gr.Button("Get Latest AI News", variant="primary")
        
        # Output areas
        summary_output = gr.Markdown("### Result\n*Click the button to start*")
        timeline_output = gr.Markdown("### Timeline\n*No steps yet*")
        
        # On button click, run agent and update outputs
        btn.click(run_agent, inputs=[], outputs=[summary_output, timeline_output])
    
    return demo

if __name__ == "__main__":
    ui = create_ui()
    ui.launch()