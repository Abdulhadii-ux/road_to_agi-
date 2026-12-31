import pandas as pd
import pytest

from src.data_loader import DataLoader


def test_loads_valid_file(tmp_path):
    row = {c: ["x"] for c in DataLoader.MODEL_COLUMNS}
    pd.DataFrame(row).to_csv(tmp_path / "models.csv", index=False)
    assert len(DataLoader(tmp_path).load_models()) == 1


def test_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        DataLoader(tmp_path).load_models()


def test_missing_column(tmp_path):
    pd.DataFrame({"Model": ["x"]}).to_csv(tmp_path / "models.csv", index=False)
    with pytest.raises(ValueError):
        DataLoader(tmp_path).load_models()


def test_all_models_file(tmp_path):
    row = {c: ["x"] for c in DataLoader.MODEL_COLUMNS}
    pd.DataFrame(row).to_csv(tmp_path / "all_models.csv", index=False)
    assert len(DataLoader(tmp_path).load_models("all")) == 1
