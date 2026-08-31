from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

load_dotenv()

llm = ChatGroq(
    model="qwen/qwen3.6-27b",
    temperature=0.3,
    groq_api_key=os.getenv("GROQ_API_KEY")
)

def investigator_node(state):
    features_text = "\n".join([f"- {f['feature']}: impact {f['impact']}" for f in state["shap_features"]])
    cases_text = "\n".join([c["text"] for c in state["similar_cases"]])

    prompt = f"""You are a fraud investigator reviewing a flagged transaction.

Fraud probability: {state['fraud_probability']}

Top contributing factors:
{features_text}

Similar past cases:
{cases_text}

Write a 3-4 sentence investigation summary: what pattern this resembles,
why it was flagged, and your risk assessment (low/medium/high)."""

    response = llm.invoke(prompt)
    state["investigation_notes"] = response.content
    return state