"""Dashboard class: prepares the data shown on each web page."""
from pathlib import Path

import pandas as pd

from src.config import COUNTRIES
from src.data_cleaner import DataCleaner
from src.data_loader import DataLoader
from src.forecaster import Forecaster
from src.readable import words
from src.milestones import MILESTONES, MilestoneChecker, frontier_models
from src.trend_analyzer import TrendAnalyzer
from tracker import plots

LABELS = {"compute": "Training compute (FLOP)", "parameters": "Parameters"}


class Dashboard:
    def __init__(self, base_dir, dataset="notable"):
        self.base_dir = Path(base_dir)
        loader, cleaner = DataLoader(self.base_dir / "data" / "raw"), DataCleaner()
        self.dataset = dataset
        models = cleaner.clean_models(loader.load_models(dataset))
        publications = cleaner.clean_publications(loader.load_publications())
        # keep only the countries we study
        self.models = models[models["country"].isin(COUNTRIES)].reset_index(drop=True)
        self.publications = publications[publications["country"].isin(COUNTRIES)]

    def overview(self):
        analyzer = TrendAnalyzer(self.models)
        months = analyzer.doubling_time_months()
        factor = analyzer.annual_growth_factor()
        totals = self.models["country"].value_counts()
        per_year = self.models.groupby(["country", "year"]).size().reset_index(name="models")
        last_year = int(self.publications["year"].max())
        latest = self.publications[self.publications["year"] == last_year]
        papers = []
        for i in range(len(latest)):
            papers.append(f"{latest['country'].iloc[i]} {latest['publications'].iloc[i]:,.0f}")
        graphs = [
            {"title": "1. Training compute keeps growing exponentially",
             "what": "Each dot is one model, coloured by country. The y-axis is log scale, "
                     "so a straight line means steady exponential growth.",
             "finding": f"Compute grows about {factor:.1f}x per year and doubles every "
                        f"{months:.0f} months.",
             "chart": plots.trend_chart(self.models)},
            {"title": "2. Notable AI models per year, by country",
             "what": "How many notable models each country released every year.",
             "finding": "Total models: " + ", ".join(
                 f"{c} {totals.get(c, 0)}" for c in COUNTRIES) + ".",
             "chart": plots.lines_by_country(per_year, "models",
                                             "Notable models per year", "Models")},
        ]
        return {"months": f"{months:.1f}" if months else "n/a",
                "count": len(self.models), "country": totals.index[0], "graphs": graphs,
                "papers": ", ".join(papers), "papers_year": last_year}

    def filter(self, year_from=None, year_to=None, company="", country=""):
        data = self.models
        if year_from:
            data = data[data["year"] >= year_from]
        if year_to:
            data = data[data["year"] <= year_to]
        if company:
            data = data[data["company"] == company]
        if country:
            data = data[data["country"] == country]
        return data

    def explore(self, **filters):
        data = self.filter(**filters)
        shown = data[["model", "date", "company", "country", "parameters", "compute"]].copy()
        shown["parameters"] = shown["parameters"].map(words)
        shown["compute"] = shown["compute"].map(words)
        return {"rows": len(data),
                "companies": sorted(self.models["company"].value_counts().head(10).index),
                "countries": COUNTRIES,
                "years": (int(self.models["year"].min()), int(self.models["year"].max())),
                "table": shown.tail(15).to_html(index=False, classes="t", na_rep="")}

    def forecast(self, column="compute", end_year=2030):
        try:
            forecaster = Forecaster(self.models, column)
        except ValueError as error:
            return {"error": str(error)}
        table = forecaster.forecast(end_year)
        shown = table.copy()
        for name in ["estimate", "low", "high"]:
            shown[name] = shown[name].map(words)
        return {"chart": plots.range_chart(table, f"{LABELS[column]}: typical model"),
                "backtest": self.backtest(),
                "metrics": forecaster.evaluate(),
                "table": shown.to_html(index=False, classes="t")}

    def milestones(self, speed=1.0, level=None):
        frontier = frontier_models(self.models)
        try:
            forecast = Forecaster(frontier).forecast(2035)
        except ValueError as error:
            return {"error": str(error)}
        levels = dict(MILESTONES)
        if level:                      # the visitor's own compute level
            levels[f"Your level ({words(level)} FLOP)"] = level
        checker = MilestoneChecker(forecast, frontier["compute"].max(), levels)
        return {"chart": plots.range_chart(checker.what_if(speed),
                                           "Largest model per year (compute)"),
                "table": checker.check(speed).to_html(index=False, classes="t")}

    def backtest(self, cutoff=2022):
        """Train only on data up to 'cutoff', then compare with what really happened."""
        frontier = frontier_models(self.models)
        frontier = frontier[frontier["year"] >= 2012]
        last_year = int(frontier["year"].max())
        try:
            table = Forecaster(frontier[frontier["year"] <= cutoff], "compute", 2012).forecast(last_year)
        except ValueError:
            return None
        rows = []
        inside = 0
        for i in range(len(table)):
            year = int(table["year"].iloc[i])
            actual = frontier[frontier["year"] == year]["compute"].max()
            if pd.isna(actual):
                continue
            low, high = table["low"].iloc[i], table["high"].iloc[i]
            ok = low <= actual <= high
            inside += ok
            rows.append({"year": year, "actual": words(actual),
                         "estimate": words(table["estimate"].iloc[i]),
                         "range": f"{words(low)} to {words(high)}", "inside": "yes" if ok else "no"})
        return {"rows": rows,
                "inside": int(inside), "total": len(rows), "cutoff": cutoff}

    def quality(self):
        """How many values are missing in the main columns."""
        rows = []
        for column, label in [("compute", "Training compute"), ("parameters", "Parameters"),
                              ("company", "Company"), ("country", "Country")]:
            if column in ("company", "country"):
                missing = (self.models[column] == "Unknown").sum()
            else:
                missing = self.models[column].isna().sum()
            rows.append({"label": label, "missing": int(missing),
                         "percent": round(100 * missing / len(self.models))})
        return rows

    def road(self):
        """Our trend for the largest models in 2030, to compare with Epoch's analysis."""
        frontier = frontier_models(self.models)
        try:
            table = Forecaster(frontier).forecast(2030)
        except ValueError:
            return {"trend": None}
        row = table[table["year"] == 2030].iloc[0]
        return {"trend": {"low": words(row["low"]), "estimate": words(row["estimate"]),
                          "high": words(row["high"])}}
