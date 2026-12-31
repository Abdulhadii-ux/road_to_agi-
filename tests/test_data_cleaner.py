import pandas as pd

from src.data_cleaner import DataCleaner


def raw_models():
    rows = [
        ["A", "2020-01-01", "DeepMind", "United States of America", 100, 1e20],
        ["A", "2020-01-01", "DeepMind", "United States of America", 100, 1e20],
        ["B", "2021-05-01", "Meta AI,MIT", None, None, 1e21],
        ["C", "bad date", "X", "UK", 5, 5],
    ]
    return pd.DataFrame(rows, columns=list(DataCleaner.RENAME))


def test_clean_models():
    df = DataCleaner().clean_models(raw_models())
    assert list(df["model"]) == ["A", "B"]
    assert list(df["company"]) == ["Google", "Meta"]
    assert list(df["country"]) == ["United States", "Unknown"]
    assert df["log_compute"].iloc[0] == 20
    assert pd.isna(df["parameters"].iloc[1])


def test_yearly_growth():
    cleaner = DataCleaner()
    yearly = cleaner.yearly_growth(cleaner.clean_models(raw_models()))
    assert yearly["compute_growth_x"].iloc[1] == 10


def test_clean_publications():
    raw = pd.DataFrame({"Entity": ["World", "World"], "Code": ["W", "W"],
                        "Year": [2020, 2020], "Articles": [5, 5]})
    df = DataCleaner().clean_publications(raw)
    assert len(df) == 1 and df["publications"].iloc[0] == 5
