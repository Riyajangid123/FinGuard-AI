from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OrdinalEncoder
from sklearn.impute import SimpleImputer
import xgboost as xgb

class DataPreprocessing:
    def __init__(self, data):
        self.data = data

    def build_pipeline(self):
        low_card_cols = ["ProductCD", "card4", "card6", "DeviceType"]
        high_card_cols = ["P_emaildomain", "R_emaildomain", "id_30", "id_31", "DeviceInfo"]

        numeric_cols = self.data.select_dtypes(include="number").columns.tolist()
        numeric_cols = [c for c in numeric_cols if c not in ["isFraud", "TransactionID"]]

        all_categorical = self.data.select_dtypes(include="object").columns.tolist()
        remaining_cat_cols = [c for c in all_categorical if c not in low_card_cols + high_card_cols]

        low_card_cols = low_card_cols + remaining_cat_cols

        low_card_transformer = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="constant", fill_value="missing")),
            ("encoder", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1))
        ])

        numeric_transformer = Pipeline(steps=[
            ("imputer", SimpleImputer(strategy="median"))
        ])

        preprocessor = ColumnTransformer(transformers=[
            ("low_card", low_card_transformer, low_card_cols),
            ("num", numeric_transformer, numeric_cols)
        ], remainder="drop")

        model_pipeline = Pipeline(steps=[
            ("preprocessor", preprocessor),
            ("classifier", xgb.XGBClassifier(
                n_estimators=200,
                max_depth=6,
                scale_pos_weight=20,
                eval_metric="aucpr",
                random_state=42
            ))
        ])

        return model_pipeline