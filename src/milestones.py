"""Rule-based milestone checker with a 'What if?' growth-speed setting."""
import numpy as np
import pandas as pd

# Example compute levels chosen by us. They are NOT proven AGI thresholds.
MILESTONES = {
    "10^26 FLOP": 1e26,
    "10^27 FLOP": 1e27,
    "10^28 FLOP": 1e28,
    "10^29 FLOP": 1e29,
}


def frontier_models(models):
    """The largest-compute model of each year."""
    data = models.dropna(subset=["compute"])
    return data.loc[data.groupby("year")["compute"].idxmax()]


class MilestoneChecker:
    def __init__(self, forecast, observed_max, milestones=MILESTONES):
        self.forecast = forecast.reset_index(drop=True)
        self.observed_max = observed_max
        self.milestones = milestones

    def what_if(self, speed=1.0):
        """speed 1 = current trend, 0.5 = half as fast, 2 = twice as fast."""
        table = self.forecast.copy()
        logs = np.log10(table[["estimate", "low", "high"]])
        slope = logs["estimate"].iloc[1] - logs["estimate"].iloc[0]
        steps = np.arange(1, len(table) + 1)
        shift = (speed - 1) * slope * steps
        for column in logs:
            table[column] = 10 ** (logs[column] + shift)
        return table

    def check(self, speed=1.0):
        table = self.what_if(speed)
        rows = []
        for name, level in self.milestones.items():
            reached = self.observed_max >= level
            row = {"milestone": name,
                   "status": "already in data" if reached else "projected"}
            for label, column in [("earliest", "high"), ("expected", "estimate"),
                                  ("latest", "low")]:
                years = table.loc[table[column] >= level, "year"]
                if reached:
                    row[label] = "-"
                elif years.empty:
                    row[label] = f"after {table['year'].iloc[-1]}"
                else:
                    row[label] = str(years.iloc[0])
            rows.append(row)
        return pd.DataFrame(rows)
