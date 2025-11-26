# src/agent.py
import os
import requests
from dotenv import load_dotenv

# Load .env from project root (one level up from src/)
project_root = os.path.dirname(os.path.dirname(__file__))
env_path = os.path.join(project_root, ".env")
load_dotenv(env_path)

# Environment keys
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
CSE_ID = os.getenv("CSE_ID")  # Google Custom Search Engine ID

# Try to import clients if available
use_gemini = False
use_openai = False
genai = None
openai = None

if GEMINI_API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=GEMINI_API_KEY)
        use_gemini = True
        print("Using Gemini (google.generativeai).")
    except Exception as e:
        print("Gemini client not available or failed to configure:", e)
        use_gemini = False

if not use_gemini and OPENAI_API_KEY:
    try:
        import openai
        openai.api_key = OPENAI_API_KEY
        use_openai = True
        print("Using OpenAI client.")
    except Exception as e:
        print("OpenAI client not available or failed to configure:", e)
        use_openai = False

# --- Research Agent ---
class ResearchAgent:
    def __init__(self):
        pass

    def search(self, query: str, k: int = 5) -> str:
        """
        If GOOGLE_API_KEY and CSE_ID available, perform a Google Custom Search and return concatenated snippets.
        Otherwise return a mock 'scraped' text assembled from the topic for demo purposes.
        """
        if GOOGLE_API_KEY and CSE_ID:
            try:
                url = "https://www.googleapis.com/customsearch/v1"
                params = {"q": query, "key": GOOGLE_API_KEY, "cx": CSE_ID, "num": k}
                resp = requests.get(url, params=params, timeout=10)
                data = resp.json()
                snippets = []
                for item in data.get("items", []):
                    snippet = item.get("snippet") or item.get("title") or item.get("pagemap", {}).get("metatags", [{}])[0].get("og:description", "")
                    snippets.append(snippet)
                if snippets:
                    return "\n\n".join(snippets)
            except Exception as e:
                print("Google CSE search failed:", e)

        # Fallback/mock text - deterministic and safe for demos
        mock_text = (
            f"Topline overview for '{query}':\n\n"
            f"1) Definition and context: {query} is an important topic with growing impact.\n"
            f"2) Recent trends: many organizations are adopting solutions related to {query}.\n"
            f"3) Benefits: improved efficiency, better outcomes, and cost savings are commonly reported.\n"
            f"4) Challenges: privacy, data quality, and infrastructure.\n\n"
            f"Example sources: (mock) Journal A summary, Blog B analysis, Report C findings."
        )
        return mock_text

# --- Summarizer Agent ---
class SummarizerAgent:
    def __init__(self):
        pass

    def summarize(self, text: str, max_words: int = 150) -> str:
        """
        Use Gemini or OpenAI if configured; otherwise use a simple extractive fallback.
        """
        if use_gemini and genai is not None:
            try:
                model = genai.GenerativeModel("gemini-1.5")
                resp = model.generate_content(f"Summarize the following text in ~120-180 words:\n\n{text}")
                # resp may be object; try to access .text or str fallback
                return getattr(resp, "text", str(resp)).strip()
            except Exception as e:
                print("Gemini summarize failed:", e)

        if use_openai and openai is not None:
            try:
                resp = openai.ChatCompletion.create(
                    model="gpt-4o-mini" if "gpt-4o-mini" in openai.Model.list()["data"][0]["id"] else "gpt-4o",
                    messages=[{"role": "user", "content": f"Summarize the following text in ~150 words:\n\n{text}"}],
                    max_tokens=400,
                    temperature=0.2,
                )
                return resp["choices"][0]["message"]["content"].strip()
            except Exception as e:
                # some OpenAI accounts may not have model list access; fallback to another call
                try:
                    resp = openai.ChatCompletion.create(
                        model="gpt-4o",
                        messages=[{"role":"user","content": f"Summarize the following text in ~150 words:\n\n{text}"}],
                        max_tokens=400,
                        temperature=0.2,
                    )
                    return resp["choices"][0]["message"]["content"].strip()
                except Exception as e2:
                    print("OpenAI summarize failed:", e2)

        # Extractive fallback: take first N words / important sentences
        words = text.split()
        if len(words) <= max_words:
            return text.strip()
        # crude sentence-like split by periods and take first 3 sentences if available
        sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
        if len(sentences) >= 3:
            summary = ". ".join(sentences[:3]).strip()
            if not summary.endswith("."):
                summary += "."
            return summary
        # else return first max_words words
        return " ".join(words[:max_words]) + "..."

# --- Insight Extraction Agent ---
class InsightAgent:
    def __init__(self):
        pass

    def extract(self, text: str, k: int = 5):
        """
        Extract k key insight bullet points. Use LLM if available, otherwise simple heuristics.
        """
        if use_gemini and genai is not None:
            try:
                model = genai.GenerativeModel("gemini-1.5")
                resp = model.generate_content(f"Extract {k} concise key insights (bullet points) from the text below:\n\n{text}")
                return getattr(resp, "text", str(resp)).strip()
            except Exception as e:
                print("Gemini insight extraction failed:", e)

        if use_openai and openai is not None:
            try:
                resp = openai.ChatCompletion.create(
                    model="gpt-4o",
                    messages=[{"role":"user","content": f"Extract {k} concise key insights (bullet points) from the text below:\n\n{text}"}],
                    temperature=0.2,
                    max_tokens=300
                )
                return resp["choices"][0]["message"]["content"].strip()
            except Exception as e:
                print("OpenAI insight extraction failed:", e)

        # Fallback heuristic: split into sentences and pick those with keywords
        candidates = []
        text_lower = text.lower()
        sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
        keywords = ["impact", "benefit", "challenge", "trend", "study", "report", "data", "increase", "decrease", "improve"]
        for s in sentences:
            low = s.lower()
            if any(k in low for k in keywords):
                candidates.append(s)
            if len(candidates) >= k:
                break
        # if not enough candidates, pad with leading sentences
        if len(candidates) < k:
            for s in sentences:
                if s not in candidates:
                    candidates.append(s)
                if len(candidates) >= k:
                    break
        # Format as bullet points
        bullets = "\n".join([f"- {c.strip()}" for c in candidates[:k]])
        return bullets

# --- Document / Writer Agent ---
class DocumentAgent:
    def __init__(self):
        pass

    def generate(self, topic: str, summary: str, insights: str, style: str = "report"):
        """
        Return a markdown-styled document string for the given components.
        """
        doc = []
        doc.append(f"# Research Report: {topic}\n")
        doc.append("## Executive Summary\n")
        doc.append(summary + "\n")
        doc.append("## Key Insights\n")
        # If insights already bullet formatted, include as-is; else split lines
        if insights.strip().startswith("-") or "\n-" in insights:
            doc.append(insights + "\n")
        else:
            # try to format lines
            lines = [l.strip() for l in insights.split("\n") if l.strip()]
            if lines:
                for line in lines:
                    if not line.startswith("-"):
                        doc.append(f"- {line}\n")
                    else:
                        doc.append(line + "\n")
            else:
                doc.append("- No key insights available\n")

        doc.append("## Sources\n")
        doc.append("Generated from available sources and internal summary (mock/demo).")
        return "\n".join(doc)
