import pandas as pd

from src.milestones import MilestoneChecker, frontier_models


def checker():
    years = list(range(2027, 2033))
    values = [10.0 ** (y - 2001) for y in years]   # 1e26 in 2027
    forecast = pd.DataFrame({"year": years, "estimate": values,
                             "low": [v / 10 for v in values],
                             "high": [v * 10 for v in values]})
    return MilestoneChecker(forecast, observed_max=1e25,
                            milestones={"a": 1e25, "b": 1e28})


def test_check():
    result = checker().check()
    assert result["status"].iloc[0] == "already in data"
    assert list(result.iloc[1][["earliest", "expected", "latest"]]) == ["2028", "2029", "2030"]


def test_slower_growth_is_later():
    assert checker().check(0.5)["expected"].iloc[1] > "2029"


def test_frontier():
    data = pd.DataFrame({"year": [2020, 2020, 2021], "compute": [1.0, 5.0, 2.0]})
    assert list(frontier_models(data)["compute"]) == [5.0, 2.0]
