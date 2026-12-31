"""Rule-based milestone checker with a 'What if?' growth-speed setting."""
import numpy as np
import pandas as pd

from src.readable import words

# Example compute levels chosen by us. They are NOT proven AGI thresholds.
MILESTONES = {f"{words(level)} FLOP": level for level in [1e26, 1e27, 1e28, 1e29]}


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
        """Change the growth speed. 1 = today's trend, 0.5 = half as fast, 2 = twice."""
        table = self.forecast.copy()
        # growth per year in log10 units, taken from the first two forecast years
        slope = np.log10(table["estimate"].iloc[1]) - np.log10(table["estimate"].iloc[0])
        for i in range(len(table)):
            extra = (speed - 1) * slope * (i + 1)
            for column in ["estimate", "low", "high"]:
                table.loc[i, column] = table.loc[i, column] * 10 ** extra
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
