"""Growth rates and summary statistics."""
import numpy as np


class TrendAnalyzer:
    def __init__(self, models):
        self.models = models

    def annual_growth_factor(self, column="compute"):
        """Average 'times bigger per year', from a straight line fit on log10 values."""
        data = self.models.dropna(subset=[column])
        if data["year"].nunique() < 2:
            return None
        slope = np.polyfit(data["year"], np.log10(data[column]), 1)[0]
        return float(10 ** slope)

    def doubling_time_months(self, column="compute"):
        factor = self.annual_growth_factor(column)
        if factor is None or factor <= 1:
            return None
        return float(12 * np.log(2) / np.log(factor))

    def summary(self, column="compute"):
        return self.models[column].describe()

    def top(self, column="company", n=10):
        known = self.models[self.models[column] != "Unknown"]
        return known[column].value_counts().head(n)

    def models_by_country_year(self, n=8):
        """Table of model counts: top countries (rows) by year (columns)."""
        data = self.models[self.models["country"].isin(self.top("country", n).index)]
        return data.groupby(["country", "year"]).size().unstack(fill_value=0)
