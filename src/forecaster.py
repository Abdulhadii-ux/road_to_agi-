"""Linear regression on log10 values, which models exponential growth."""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score


class Forecaster:
    def __init__(self, models, column="compute", start_year=2015):
        data = models.dropna(subset=[column])
        data = data[data["year"] >= start_year].sort_values("date")
        if len(data) < 10:
            raise ValueError(f"Not enough data to forecast {column}")
        self.x = self._decimal_year(data["date"]).to_numpy().reshape(-1, 1)
        self.y = np.log10(data[column].to_numpy(dtype=float))

    @staticmethod
    def _decimal_year(dates):
        return dates.dt.year + (dates.dt.dayofyear - 1) / 365.25

    def evaluate(self, test_share=0.2):
        """Train on older models, test on the newest ones (no peeking ahead).
        MAE is in log10 units: 1.0 means wrong by about 10 times."""
        cut = int(len(self.y) * (1 - test_share))
        model = LinearRegression().fit(self.x[:cut], self.y[:cut])
        predicted = model.predict(self.x[cut:])
        return {"r2": float(r2_score(self.y[cut:], predicted)),
                "mae_log10": float(mean_absolute_error(self.y[cut:], predicted)),
                "train_size": cut, "test_size": len(self.y) - cut}

    def forecast(self, end_year=2030, z=1.96):
        """Yearly (mid-year) estimate with an approximate 95% range for one model."""
        model = LinearRegression().fit(self.x, self.y)
        n = len(self.y)
        residual_std = np.sqrt(np.sum((self.y - model.predict(self.x)) ** 2) / (n - 2))
        years = np.arange(int(self.x.max()) + 1, end_year + 1)
        points = years + 0.5
        mean = model.predict(points.reshape(-1, 1))
        spread = self.x.ravel() - self.x.mean()
        error = residual_std * np.sqrt(
            1 + 1 / n + (points - self.x.mean()) ** 2 / np.sum(spread ** 2))
        return pd.DataFrame({"year": years, "estimate": 10 ** mean,
                             "low": 10 ** (mean - z * error),
                             "high": 10 ** (mean + z * error)})
