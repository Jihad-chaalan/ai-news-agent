# # src/webhook/notion.py
# import os
# import sys
# import json
# import requests
# from datetime import datetime
# from dotenv import load_dotenv
# from typing import List, Dict

# load_dotenv()

# NOTION_TOKEN = os.getenv("NOTION_TOKEN")
# NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

# def send_to_notion(summary: str, articles: List[Dict]) -> str:
#     """Create a Notion page with summary and sources."""
#     sources_text = "\n".join([f"• {a['title']}: {a['url']}" for a in articles[:5]])[:500]
#     url = "https://api.notion.com/v1/pages"
#     headers = {
#         "Authorization": f"Bearer {NOTION_TOKEN}",
#         "Content-Type": "application/json",
#         "Notion-Version": "2022-06-28"
#     }
#     payload = {
#         "parent": {"database_id": NOTION_DATABASE_ID},
#         "properties": {
#             "Name": {"title": [{"text": {"content": f"AI News – {datetime.now().strftime('%Y-%m-%d %H:%M')}"}}]},
#             "Summary": {"rich_text": [{"text": {"content": summary[:2000]}}]},
#             "Sources": {"rich_text": [{"text": {"content": sources_text}}]},
#             "Date": {"date": {"start": datetime.now().isoformat()}}
#         }
#     }
#     response = requests.post(url, json=payload, headers=headers, timeout=30)
#     response.raise_for_status()
#     return response.json()["id"]

# # When run as a standalone script (subprocess), read arguments and print the result
# if __name__ == "__main__":
#     summary = sys.argv[1]
#     articles = json.loads(sys.argv[2])
#     page_id = send_to_notion(summary, articles)
#     print(page_id)


# src/webhook/notion.py
import os
import sys
import json
import requests
from datetime import datetime
from dotenv import load_dotenv
from typing import List, Dict

# Load environment variables from .env file (for direct runs)
load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

def _send_to_notion_direct(summary: str, articles: List[Dict]) -> str:
    """Actual API call (no subprocess)."""
    sources_text = "\n".join([f"• {a['title']}: {a['url']}" for a in articles[:5]])[:500]
    url = "https://api.notion.com/v1/pages"
    headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }
    payload = {
        "parent": {"database_id": NOTION_DATABASE_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": f"AI News – {datetime.now().strftime('%Y-%m-%d %H:%M')}"}}]},
            "Summary": {"rich_text": [{"text": {"content": summary[:2000]}}]},
            "Sources": {"rich_text": [{"text": {"content": sources_text}}]},
            "Date": {"date": {"start": datetime.now().isoformat()}}
        }
    }
    response = requests.post(url, json=payload, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()["id"]

def send_to_notion(summary: str, articles: List[Dict]) -> str:
    """
    Sends data to Notion. If the current process already made network calls (Tavily/Groq),
    spawn a clean subprocess to avoid SSL hangs. Otherwise call directly.
    """
    # Heuristic: if the 'tavily' module is already imported, use subprocess
    if 'tavily' in sys.modules or 'langchain_groq' in sys.modules:
        import subprocess
        # Get absolute path to this script
        script_path = os.path.abspath(__file__)
        env = os.environ.copy()
        # Mark that we are in subprocess to avoid recursion
        env["NOTION_SUBPROCESS"] = "1"
        articles_json = json.dumps(articles)
        result = subprocess.run(
            [sys.executable, script_path, summary, articles_json],
            capture_output=True,
            text=True,
            timeout=60,
            env=env,
            cwd=os.path.dirname(script_path)
        )
        if result.returncode != 0:
            raise RuntimeError(f"Notion subprocess failed: {result.stderr}")
        return result.stdout.strip()
    else:
        # No prior network calls, safe to call directly
        return _send_to_notion_direct(summary, articles)

# When run as a standalone script (subprocess), read arguments and print the result
if __name__ == "__main__":
    # Only run this block when called as subprocess
    if os.environ.get("NOTION_SUBPROCESS") == "1":
        summary = sys.argv[1]
        articles = json.loads(sys.argv[2])
        page_id = _send_to_notion_direct(summary, articles)
        print(page_id)