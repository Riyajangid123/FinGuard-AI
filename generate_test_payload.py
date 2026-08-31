import pandas as pd
import json
import joblib

df = pd.read_csv("data/processed/train.csv")

fraud_row = df[df["isFraud"] == 1].drop(columns=["isFraud"]).iloc[0].to_dict()
fraud_row = {k: (None if pd.isna(v) else v) for k, v in fraud_row.items()}

payload = {
    "transaction_id": "TX_TEST_FRAUD_001",
    "transaction": fraud_row
}

with open("test_payload.json", "w") as f:
    json.dump(payload, f, indent=2)

print("Saved to test_payload.json")
print(json.dumps(payload, indent=2)[:500], "...")  # preview


df = pd.read_csv("data/processed/train.csv")  
pipeline = joblib.load("model/fraud_pipeline.pkl")

fraud_df = df[df["isFraud"] == 1].drop(columns=["isFraud"])
probs = pipeline.predict_proba(fraud_df)[:, 1]

# Find a fraud row the model is actually confident about
high_conf_idx = probs.argmax()
high_conf_row = fraud_df.iloc[high_conf_idx].to_dict()
high_conf_row = {k: (None if pd.isna(v) else v) for k, v in high_conf_row.items()}

print(f"Model probability for this row: {probs[high_conf_idx]:.4f}")

payload = {
    "transaction_id": "TX_HIGH_CONF_FRAUD",
    "transaction": high_conf_row
}

with open("test_payload_high_conf.json", "w") as f:
    json.dump(payload, f, indent=2)

print("Saved to test_payload_high_conf.json")