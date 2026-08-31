import shap
import pandas as pd

class ShapeExplainer:
    def __init__(self, pipeline):
        self.pipeline = pipeline
        self.preprocessor = pipeline.named_steps["preprocessor"]
        self.model = pipeline.named_steps["classifier"]
        self.explainer = shap.TreeExplainer(self.model)
        self.feature_names = self.preprocessor.get_feature_names_out()

    def explain(self, X_raw, top_n=5):
        X_transformed = self.preprocessor.transform(X_raw)
        X_df = pd.DataFrame(X_transformed, columns=self.feature_names)
        shap_values = self.explainer.shap_values(X_df)

        results = []
        for i in range(len(X_df)):
            pairs = sorted(zip(self.feature_names, shap_values[i]), key=lambda x: abs(x[1]), reverse=True)[:top_n]
            results.append([{"feature": f, "impact": round(float(v), 4)} for f, v in pairs])
        return results