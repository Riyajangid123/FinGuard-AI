from langchain_groq import ChatGroq
import os
from dotenv import load_dotenv

load_dotenv()

import re

def clean_llm_output(text: str) -> str:
    # If the model wraps final answer after a marker, extract just that
    if "Summary:" in text:
        # Take everything from the last occurrence of "Summary:" onward
        # (in case reasoning repeats "Summary:" while drafting, use the last one)
        idx = text.rfind("Summary:")
        return text[idx:].strip()
    return text.strip()

llm = ChatGroq(
    model="qwen/qwen3.6-27b",
    temperature=0.3,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

def report_node(state, language: str = "English"):
    prompt = f"""You are a fraud investigator reviewing a flagged transaction.

Transaction ID: {state['transaction_id']}
Fraud probability: {state['fraud_probability']}
Investigation notes: {state['investigation_notes']}

Write ONLY the final case report in {language} — no reasoning, no self-checking, no meta-commentary.
Format exactly as:
Summary: [2 sentences]
Risk Level: [1 sentence]
Recommended Action: [1 sentence]

Output nothing except these three labeled sections, written entirely in {language}."""

    response = llm.invoke(prompt)
    state["final_report"] = clean_llm_output(response.content)
    return state