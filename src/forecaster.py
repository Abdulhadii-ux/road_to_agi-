"""Forecasting: a straight line fitted on log10 values (exponential growth)."""
import numpy as np
import pandas as pd


class Forecaster:
    def __init__(self, models, column="compute", start_year=2015):
        data = models.dropna(subset=[column])
        data = data[data["year"] >= start_year].sort_values("date")
        if len(data) < 10:
            raise ValueError(f"Not enough data to forecast {column}")
        self.x = self._decimal_year(data["date"]).to_numpy(dtype=float)  # e.g. 2021.5
        self.y = np.log10(data[column].to_numpy(dtype=float))            # log of value

    @staticmethod
    def _decimal_year(dates):
        return dates.dt.year + (dates.dt.dayofyear - 1) / 365.25

    def evaluate(self, test_share=0.2):
        """Train on the older 80%, test on the newest 20%. Returns R2 and MAE.
        MAE is in log10 units: 1.0 means the guess is off by about 10 times."""
        cut = int(len(self.y) * (1 - test_share))
        slope, intercept = np.polyfit(self.x[:cut], self.y[:cut], 1)
        predicted = slope * self.x[cut:] + intercept
        actual = self.y[cut:]
        ss_res = np.sum((actual - predicted) ** 2)
        ss_tot = np.sum((actual - actual.mean()) ** 2)
        return {"r2": float(1 - ss_res / ss_tot),
                "mae_log10": float(np.mean(np.abs(actual - predicted))),
                "train_size": cut, "test_size": len(self.y) - cut}

    def forecast(self, end_year=2030):
        """Estimate for each future year. The range is the estimate plus or
        minus 2 standard deviations of the past errors (about 95%)."""
        slope, intercept = np.polyfit(self.x, self.y, 1)
        errors = self.y - (slope * self.x + intercept)
        spread = 2 * np.std(errors)
        rows = []
        for year in range(int(self.x.max()) + 1, end_year + 1):
            log_value = slope * (year + 0.5) + intercept
            rows.append({"year": year, "estimate": 10 ** log_value,
                         "low": 10 ** (log_value - spread),
                         "high": 10 ** (log_value + spread)})
        return pd.DataFrame(rows)
