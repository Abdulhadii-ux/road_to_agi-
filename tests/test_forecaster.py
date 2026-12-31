import numpy as np
import pandas as pd
import pytest

from src.forecaster import Forecaster


def models():
    dates = pd.Series(pd.date_range("2015-01-01", periods=40, freq="90D"))
    decimal = Forecaster._decimal_year(dates)
    noise = np.random.default_rng(0).normal(0, 0.1, 40)
    return pd.DataFrame({"date": dates, "year": dates.dt.year,
                         "compute": 10 ** (20 + 0.5 * (decimal - 2015) + noise)})


def test_evaluate():
    result = Forecaster(models()).evaluate()
    assert result["test_size"] == 8 and result["mae_log10"] < 0.3


def test_forecast_range():
    table = Forecaster(models()).forecast()
    assert (table["low"] < table["estimate"]).all()
    assert (table["estimate"] < table["high"]).all()
    assert table["year"].iloc[-1] == 2030


def test_too_little_data():
    with pytest.raises(ValueError):
        Forecaster(models().head(3))
