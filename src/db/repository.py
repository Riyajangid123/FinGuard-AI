import psycopg2
import json
import os

from dotenv import load_dotenv
load_dotenv()

DB_URL = os.getenv("DATABASE_URL")
print("Using DB_URL:", DB_URL)

def get_connection():
    return psycopg2.connect(DB_URL)


def save_case(state: dict):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO fraud_cases
            (transaction_id, fraud_probability, shap_features, investigation_notes, final_report, human_decision)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (transaction_id)
        DO UPDATE SET
            fraud_probability = EXCLUDED.fraud_probability,
            shap_features = EXCLUDED.shap_features,
            investigation_notes = EXCLUDED.investigation_notes,
            final_report = EXCLUDED.final_report,
            human_decision = EXCLUDED.human_decision
    """, (
        state["transaction_id"],
        state["fraud_probability"],
        json.dumps(state["shap_features"]),
        state.get("investigation_notes", ""),
        state.get("final_report", ""),
        state.get("human_decision")
    ))

    conn.commit()
    cur.close()
    conn.close()