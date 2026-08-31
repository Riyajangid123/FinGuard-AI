import pandas as pd
import json
import os

class RagKnowledgeBuilder:
    def __init__(self, data: pd.DataFrame, sample_size: int = 300, random_state: int = 42):
        self.data = data
        self.sample_size = sample_size
        self.random_state = random_state

    def row_to_case_text(self, row) -> str:
        parts = []

        if "TransactionAmt" in row and pd.notna(row.get("TransactionAmt")):
            parts.append(f"Amount: ${row['TransactionAmt']:.2f}")

        if "ProductCD" in row and pd.notna(row.get("ProductCD")):
            parts.append(f"Product type: {row['ProductCD']}")

        if "card4" in row and pd.notna(row.get("card4")):
            parts.append(f"Card network: {row['card4']}")

        if "card6" in row and pd.notna(row.get("card6")):
            parts.append(f"Card type: {row['card6']}")

        if "DeviceType" in row and pd.notna(row.get("DeviceType")):
            parts.append(f"Device: {row['DeviceType']}")
        else:
            parts.append("Device: unknown/no identity match")

        return "Confirmed fraud case — " + ", ".join(parts) + "."

    def build_structured_cases(self) -> list[dict]:
        fraud_df = self.data[self.data["isFraud"] == 1].copy()
        sample = fraud_df.sample(
            n=min(self.sample_size, len(fraud_df)),
            random_state=self.random_state
        )

        cases = [
            {"id": f"case_{i}", "text": self.row_to_case_text(row), "source": "historical_data"}
            for i, row in sample.iterrows()
        ]
        return cases

    def save(self, cases: list[dict], output_path: str = "data/processed/rag_knowledge.json"):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(cases, f, indent=2)
        print(f"Saved {len(cases)} case notes to {output_path}")