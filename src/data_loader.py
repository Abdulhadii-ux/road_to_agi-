"""Loads the CSV files and checks they contain what the project needs."""
from pathlib import Path

import pandas as pd


class DataLoader:
    """Loads and validates the project's CSV files."""

    MODEL_COLUMNS = ["Model", "Publication date", "Organization",
                     "Country (of organization)", "Parameters",
                     "Training compute (FLOP)"]
    PUBLICATION_COLUMNS = ["Entity", "Year"]

    def __init__(self, data_dir="data/raw"):
        self.data_dir = Path(data_dir)

    def _load(self, filename, required):
        path = self.data_dir / filename
        if not path.exists():
            raise FileNotFoundError(
                f"{path} not found. Run 'python download_data.py' first.")
        df = pd.read_csv(path)
        missing = [c for c in required if c not in df.columns]
        if missing:
            raise ValueError(f"{filename} is missing columns: {missing}")
        if df.empty:
            raise ValueError(f"{filename} has no rows")
        return df

    def load_models(self, dataset="notable"):
        """dataset: 'notable' (default) or 'all' (Epoch's larger superset file)."""
        filename = {"notable": "models.csv", "all": "all_models.csv"}[dataset]
        return self._load(filename, self.MODEL_COLUMNS)

    def load_publications(self):
        return self._load("publications.csv", self.PUBLICATION_COLUMNS)
