import pandas as pd

class DataIngestion:
    def __init__(self, filepath: str):
        self.filepath = filepath

    def ingest(self) -> pd.DataFrame:
        data = pd.read_csv(self.filepath)
        return data