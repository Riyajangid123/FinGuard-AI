from sklearn.model_selection import train_test_split
from sklearn.metrics import (roc_auc_score, recall_score,precision_recall_curve,
precision_score,f1_score,classification_report,precision_recall_curve)
import joblib
import os

class ModelTrainer:
    def __init__(self, data, pipeline):
        self.data = data
        self.pipeline = pipeline

    def train(self):
        X = self.data.drop(columns=["isFraud"])
        y = self.data["isFraud"]
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, stratify=y, random_state=42
        )
        self.pipeline.fit(X_train, y_train)

        probs = self.pipeline.predict_proba(X_test)[:, 1]

        precisions, recalls, thresholds = precision_recall_curve(y_test, probs)
        print("\n--- Threshold tradeoff ---")
        for p, r, t in zip(precisions[::50], recalls[::50], thresholds[::50]):
            print(f"Threshold: {t:.2f} | Precision: {p:.2f} | Recall: {r:.2f}")

        chosen_threshold = 0.5
        preds = (probs >= chosen_threshold).astype(int)

        print(f"\n--- Metrics at threshold {chosen_threshold} ---")
        print(f"ROC-AUC: {roc_auc_score(y_test, probs):.4f}")
        print(f"Recall: {recall_score(y_test, preds):.4f}")
        print(f"Precision: {precision_score(y_test, preds):.4f}")
        print(f"F1: {f1_score(y_test, preds):.4f}")
        print(classification_report(y_test, preds))

        os.makedirs("model", exist_ok=True)
        joblib.dump(self.pipeline, "model/fraud_pipeline.pkl")

        return self.pipeline, X_test, y_test