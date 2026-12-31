"""Static Matplotlib/Seaborn charts, saved as PNG."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns


class StaticCharts:
    def __init__(self, analyzer, out_dir="charts"):
        self.analyzer = analyzer
        self.out_dir = Path(out_dir)
        self.out_dir.mkdir(parents=True, exist_ok=True)
        sns.set_theme(style="whitegrid")

    def _save(self, fig, name):
        path = self.out_dir / f"{name}.png"
        fig.tight_layout()
        fig.savefig(path, dpi=150)
        plt.close(fig)
        return path

    def line_models_per_year(self):
        counts = self.analyzer.models.groupby("year").size()
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.plot(counts.index, counts.values, marker="o")
        ax.set(title="Notable AI models per year", xlabel="Year", ylabel="Models")
        return self._save(fig, "line_models_per_year")

    def bar_top_companies(self):
        top = self.analyzer.top("company")
        fig, ax = plt.subplots(figsize=(9, 5))
        sns.barplot(x=top.values, y=top.index, ax=ax)
        ax.set(title="Top companies by number of models", xlabel="Models", ylabel="")
        return self._save(fig, "bar_top_companies")

    def scatter_log(self, column, label):
        data = self.analyzer.models.dropna(subset=[column])
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.scatter(data["date"], data[column], s=14, alpha=0.6)
        ax.set_yscale("log")
        ax.set(title=f"{label} over time (log scale)", xlabel="Release date", ylabel=label)
        return self._save(fig, f"scatter_{column}")

    def heatmap_country_year(self):
        fig, ax = plt.subplots(figsize=(12, 5))
        sns.heatmap(self.analyzer.models_by_country_year(), cmap="Blues", ax=ax)
        ax.set(title="Models by country and year", xlabel="Year", ylabel="")
        return self._save(fig, "heatmap_country_year")

    def line_publications(self, publications, entity="World"):
        data = publications[publications["country"] == entity].sort_values("year")
        fig, ax = plt.subplots(figsize=(9, 5))
        ax.plot(data["year"], data["publications"], marker="o")
        ax.set(title=f"AI publications per year: {entity}", xlabel="Year",
               ylabel="Publications")
        return self._save(fig, "line_publications")

    def save_all(self, publications):
        return [self.line_models_per_year(), self.bar_top_companies(),
                self.scatter_log("compute", "Training compute (FLOP)"),
                self.scatter_log("parameters", "Parameters"),
                self.heatmap_country_year(), self.line_publications(publications)]
