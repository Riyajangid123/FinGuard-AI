from src.DataIngestion import DataIngestion
from src.DataPreprocessing import DataPreprocessing
from src.ModelTraining import ModelTrainer
from src.ShapeExplainer import ShapeExplainer
from src.rag.RagKnowledge import RagKnowledgeBuilder


def run_pipeline():
    print("Step 1: Ingesting data...")
    ingestion = DataIngestion(filepath=r"D:\fraud_intelligence_system\data\processed\train.csv")
    data = ingestion.ingest()
    print(f"Ingested {data.shape[0]} rows, {data.shape[1]} columns\n")

    print("Step 2: Building pipeline...")
    preprocessing = DataPreprocessing(data)
    model_pipeline = preprocessing.build_pipeline()
    print("Pipeline built\n")

    print("Step 3: Training model...")
    trainer = ModelTrainer(data, model_pipeline)
    fitted_pipeline, X_test, y_test = trainer.train()
    print("Training complete. Model saved to model/fraud_pipeline.pkl\n")

    explainer = ShapeExplainer(fitted_pipeline)
    explanations = explainer.explain(X_test.head(5))
    print(explanations[0])

    rag_builder = RagKnowledgeBuilder(data, sample_size=300)
    structured_cases = rag_builder.build_structured_cases()
    rag_builder.save(structured_cases)

    print(structured_cases[0])

    return fitted_pipeline, X_test, y_test


if __name__ == "__main__":
    run_pipeline()