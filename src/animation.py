"""FuncAnimation: top companies by cumulative model count, year by year."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter


def save_race(models, path="charts/race.gif", start_year=2012):
    data = models[(models["company"] != "Unknown") & (models["year"] >= start_year)]
    if data.empty:
        return None
    years = range(int(data["year"].min()), int(data["year"].max()) + 1)
    fig, ax = plt.subplots(figsize=(8, 4.5))

    def draw(year):
        ax.clear()
        top = data[data["year"] <= year]["company"].value_counts().head(8)[::-1]
        ax.barh(top.index, top.values)
        ax.set(title=f"Cumulative notable models up to {year}", xlabel="Models")
        fig.tight_layout()

    Path(path).parent.mkdir(parents=True, exist_ok=True)
    FuncAnimation(fig, draw, frames=years).save(path, writer=PillowWriter(fps=1))
    plt.close(fig)
    return Path(path)
