import pandas as pd
import pytest

from src.charts import StaticCharts
from src.trend_analyzer import TrendAnalyzer


def models():
    years = [2020, 2021, 2022]
    return pd.DataFrame({
        "year": years, "date": pd.to_datetime([f"{y}-06-01" for y in years]),
        "compute": [1e20, 1e21, 1e22], "parameters": [1e8, 1e9, 1e10],
        "company": ["Google", "Meta", "Google"], "country": ["China"] * 3})


def test_growth():
    analyzer = TrendAnalyzer(models())
    assert analyzer.annual_growth_factor() == pytest.approx(10)
    assert analyzer.doubling_time_months() == pytest.approx(3.61, abs=0.01)


def test_charts_saved(tmp_path):
    publications = pd.DataFrame({"country": ["World"] * 2, "year": [2020, 2021],
                                 "publications": [5, 9]})
    paths = StaticCharts(TrendAnalyzer(models()), tmp_path).save_all(publications)
    assert len(paths) == 6 and all(p.exists() for p in paths)
