# FinGuard AI — Multi-Agent Fraud Investigation System

A fraud detection and investigation system that combines a trained ML model, SHAP explainability, a RAG knowledge base of historical fraud patterns, and a multi-agent LangGraph pipeline with human-in-the-loop review — not just a model that outputs a probability, but a system that investigates, explains, and routes decisions the way a fraud analyst team actually works.

**Live demo:** https://finguard-ai-ui.onrender.com
**API docs:** https://finguard-ai-backend-lh9g.onrender.com/docs

⚠️ Hosted on Render's free tier — services spin down after inactivity. The first request after idle may take 30–60 seconds to respond while the service wakes up. Subsequent requests are fast.

---

## Why this exists

Most fraud-detection portfolio projects stop at "train a classifier, report ROC-AUC." That tells you a model can rank risky transactions — it doesn't tell you what a human reviewer does with that score, why a transaction was flagged, or how the system scales investigation effort to match risk.

FinGuard AI is built around a simple idea that mirrors how real fraud teams operate: **most transactions need zero human attention, a few need an explanation, and a smaller few need a human decision.** The architecture reflects that directly — a fast deterministic model triages every transaction, and only the ambiguous or high-risk ones get expensive LLM reasoning and human review.

---

## Architecture
Transaction
     │
     ▼
Detection Node (XGBoost + SHAP)  ── fast, deterministic, runs on every transaction
     │
     ├── low risk (<0.2) ──────────────► Auto-clear ──► Persist ──► Done
     │
     ▼ (0.2+)
Retrieval Node (FAISS + embeddings) ── finds similar historical fraud cases
     │
     ▼
Investigator Agent (LLM) ── reasons over SHAP output + retrieved cases
     │
     ▼
Report Agent (LLM) ── writes the final analyst-facing case report
     │
     ├── medium risk (0.2–0.6) ───────► Auto-log ──► Persist ──► Done
     │
     ▼ (0.6+)
Human Review (LangGraph interrupt) ── pauses, analyst approves/rejects via dashboard
     │
     ▼
Persist to Postgres ──► Done


Every stage writes to a shared state object that flows through the graph, so each node only knows what it needs and nothing more — detection doesn't know about LLMs, the report agent doesn't know about SHAP internals, and so on.

---

## Tech stack

| Layer | Tools |
|---|---|
| ML model | XGBoost, scikit-learn Pipeline + ColumnTransformer |
| Explainability | SHAP (TreeExplainer) |
| RAG / retrieval | FAISS, FastEmbed (local, ONNX-based embeddings) |
| Agents / orchestration | LangGraph, LangChain, Groq (LLM inference) |
| Backend API | FastAPI, Pydantic |
| Frontend | Streamlit |
| Persistence | PostgreSQL (Supabase), psycopg2 |
| Deployment | Docker, Render |

---

## Dataset and model

Trained on the [IEEE-CIS Fraud Detection dataset](https://www.kaggle.com/c/ieee-fraud-detection) (`train_transaction.csv` + `train_identity.csv`, merged on `TransactionID`).

- **Class imbalance handling:** stratified subsampling (all fraud rows retained, non-fraud sampled at a controlled ratio) + `scale_pos_weight` in XGBoost, rather than SMOTE — chosen deliberately given the dataset's high dimensionality (300+ features) and mixed categorical/numeric types, where synthetic interpolation is less reliable.
- **Results at default threshold (0.5):**

| Metric | Score |
|---|---|
| ROC-AUC | 0.9557 |
| Recall (fraud class) | 0.81 |
| Precision (fraud class) | 0.43 |
| F1 (fraud class) | 0.56 |

- **Threshold tuning was evaluated, not assumed.** Lowering the decision threshold to 0.35 raised recall to 0.86 but dropped precision to 0.28 and lowered F1 overall — the default 0.5 threshold was kept as the better-calibrated choice, illustrating the precision/recall tradeoff explicitly rather than picking a threshold arbitrarily.
- **PR-AUC over ROC-AUC alone** was used as a secondary check, since ROC-AUC can look artificially strong on imbalanced data.

---

## Key design decisions

**Conditional routing instead of a fixed pipeline.** Every transaction runs through detection, but only transactions above a risk threshold proceed to retrieval and LLM-based investigation, and only the highest-risk subset requires human review. This avoids burning LLM calls and analyst time on the majority of transactions that don't need it — a real cost and workflow consideration, not just an engineering nicety.

**Human-in-the-loop, not full automation.** The system does not auto-reject high-risk transactions. It pauses (via LangGraph's `interrupt()`) and surfaces a full report — SHAP factors, similar past cases, investigator reasoning — for a human analyst to approve or reject. In a domain like fraud, full automation without oversight is a liability, not a feature.

**Local embeddings over hosted APIs for retrieval.** Initially built with Hugging Face's hosted inference API for embeddings; switched to local ONNX-based embeddings (FastEmbed) after evaluating memory and network-reliability tradeoffs for deployment on constrained hosting. This removed a live network dependency from the retrieval path entirely — search now runs fully offline against the pre-built FAISS index.

**Separation of "investigate" from "report."** These are two distinct LLM calls rather than one combined prompt — investigation is reasoning/exploration, the report is fixed-format output for a human reader. Splitting them allows independent tuning (e.g., different temperature settings) and keeps prompt failures isolated to one stage.

---

## What "production-grade" would actually require

This project demonstrates the core detection → explanation → investigation → review pipeline end-to-end, deployed and callable. It is not a production system, and claiming otherwise would be dishonest. Specifically, moving this toward production would require:

- **Real-time feature computation.** The model was trained on IEEE-CIS's pre-engineered features (rolling transaction counts, device-history signals, etc.). At the moment a real card is swiped, none of these exist yet — a feature store (e.g., Feast, Tecton, or a custom low-latency aggregation service) would need to sit upstream, computing these features from raw event streams in milliseconds before the model can score anything.
- **Throughput and latency at scale.** Real payment systems process thousands of transactions per second. The current synchronous FastAPI + LangGraph setup would need async request handling, a message queue (Kafka/Redis) to buffer load, and horizontal scaling behind a load balancer.
- **Resilience to external API failures.** The investigator/report agents depend on Groq's API. Production use needs retry logic, timeouts with a safe fallback (e.g., route to manual review if the LLM call fails), and rate-limit handling.
- **Security and compliance.** Current auth is a single shared API key — adequate for a demo, not for real transaction data. Production needs per-client credentials, PCI-DSS-aware handling of card data, encryption at rest, and audit-grade access controls.
- **Model monitoring and retraining.** Fraud patterns drift as fraud tactics evolve. A production system needs scheduled retraining, model versioning with rollback, and drift detection comparing live prediction distributions against training-time baselines.
- **Observability.** Structured logging, error alerting, and dashboards tracking latency, error rate, and fraud-flag rate over time — not print statements.

This system currently implements: **API key authentication**, a **password-gated dashboard**, a **Postgres audit trail** of every investigated case (including the human decision), and a **rate-limiting-ready FastAPI structure** — deliberately chosen as the highest-value, lowest-effort steps toward production-readiness within scope, with the rest listed above as explicit future work rather than glossed over.

---

## How a company would actually integrate this

This is not a tool a person manually operates per transaction. In practice:

1. A company's existing payment/checkout system calls `POST /investigate` automatically, in real time, as each transaction occurs — the same way it would call any fraud-scoring vendor's API.
2. The vast majority of transactions are auto-cleared in milliseconds, invisible to the end customer.
3. Only the small percentage flagged as genuinely ambiguous or high-risk reach a human analyst's queue — and by the time they do, the system has already retrieved similar past cases and drafted an investigation summary, so the analyst reviews a prepared case rather than raw data.

The Streamlit dashboard in this repo represents that analyst-facing review screen — the one part of the system genuinely meant for a human, in production, to interact with directly.

---

## Screenshots

**Investigation report — SHAP factors, similar past cases, and investigator reasoning:**

![Investigation report](docs/screenshots/investigation_report.png)
![SHAP chart](docs/screenshots/shap.png)

**Human-in-the-loop review — analyst approves or rejects a flagged transaction:**

![Human review](docs/screenshots/human_review.png)


---

## Project structure
fraud_intelligence_system/
├── src/
│   ├── DataIngestion.py
│   ├── DataPreprocessing.py
│   ├── ModelTrainer.py
│   ├── ShapExplainer.py
│   ├── rag/
│   │   ├── knowledge_builder.py
│   │   └── retriever.py
│   ├── agents/
│   │   ├── state.py
│   │   ├── detection_node.py
│   │   ├── retrieval_node.py
│   │   ├── investigator_node.py
│   │   ├── report_node.py
│   │   ├── human_review_node.py
│   │   ├── auto_nodes.py
│   │   ├── routing.py
│   │   └── graph.py
│   ├── db/
│   │   └── repository.py
│   └── api/
│       ├── main.py
│       ├── schemas.py
│       ├── dependencies.py
│       └── auth.py
├── data/
│   ├── raw/                  (not committed — see Setup)
│   └── processed/
├── model/                    (trained artifacts, not committed)
├── streamlit_app.py
├── build_rag_index.py
├── requirements.txt
└── README.md


---

## Setup

**1. Clone and install**
```bash
git clone <your-repo-url>
cd fraud_intelligence_system
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
```

**2. Get the dataset**

Download `train_transaction.csv` and `train_identity.csv` from the [IEEE-CIS Fraud Detection competition](https://www.kaggle.com/c/ieee-fraud-detection/data) (requires a Kaggle account and accepting competition rules), and place them in `data/raw/`.

**3. Environment variables**

Create a `.env` file in the project root:

DATABASE_URL=your_postgres_connection_string
GROQ_API_KEY=your_groq_api_key
API_SECRET_KEY=choose_a_secret_key
DASHBOARD_PASSWORD=choose_a_dashboard_password
RAG_EMBEDDING_MODEL=BAAI/bge-small-en-v1.5


**4. Build the pipeline**
```bash
python main.py              # ingest, preprocess, train, save model
python build_rag_index.py   # build the FAISS knowledge base
```

**5. Run the system**
```bash
# Terminal 1
uvicorn src.api.main:app --reload --reload-dir src --port 8000

# Terminal 2
streamlit run streamlit_app.py
```

---

## Future work

- Real-time feature engineering layer (feature store) upstream of the model
- Threshold and routing values (0.2 / 0.6) tuned against a labeled cost matrix rather than fixed defaults
- Swap FAISS for a persistent vector database (Qdrant) for multi-instance deployments
- Multilingual report generation (prompt-level support exists; not yet load-tested across languages)
- Structured logging and basic observability dashboard
- Per-client API key management instead of a single shared key

---

## Author

Riya Jangid — Data Scientist, Machine Learning & Generative AI
[LinkedIn](https://linkedin.com/in/riya-jangid) · [GitHub](https://github.com/Riyajangid123)

