"""Matplotlib charts for the web pages. They are drawn from pandas data and returned as SVG."""
import io

import numpy as np
from src.config import COUNTRIES
from matplotlib.ticker import FuncFormatter
from src.forecaster import Forecaster
from src.readable import words

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

matplotlib.rcParams["svg.fonttype"] = "none"   # keep text as real text


def axis_words(value, position):
    """Axis label in words, for example 1e9 -> '1 billion'."""
    return words(value)


def to_svg(fig):
    """Draw the chart as SVG text (vector graphics): no picture file is used."""
    buffer = io.StringIO()
    fig.tight_layout()
    fig.savefig(buffer, format="svg")
    plt.close(fig)
    text = buffer.getvalue()
    return text[text.index("<svg"):]


def line(x, y, title, ylabel):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(x, y, marker="o")
    ax.set(title=title, xlabel="Year", ylabel=ylabel)
    return to_svg(fig)


def lines_by_country(table, value, title, ylabel):
    """One line per country. 'table' has the columns country, year and 'value'."""
    fig, ax = plt.subplots(figsize=(8, 4))
    for country in COUNTRIES:
        part = table[table["country"] == country].sort_values("year")
        ax.plot(part["year"], part[value], marker="o", label=country)
    ax.set(title=title, xlabel="Year", ylabel=ylabel)
    ax.legend()
    return to_svg(fig)


def range_chart(table, title):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.fill_between(table["year"], table["low"], table["high"], alpha=0.25,
                    label="approx. 95% range")
    ax.plot(table["year"], table["estimate"], marker="o", label="estimate")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(axis_words))
    ax.set(title=title, xlabel="Year", ylabel="Value (log scale)")
    ax.legend()
    return to_svg(fig)


def trend_chart(data):
    """Training compute of each model with the fitted exponential trend line."""
    data = data.dropna(subset=["compute"])
    x = Forecaster._decimal_year(data["date"]).to_numpy(dtype=float)
    slope, intercept = np.polyfit(x, np.log10(data["compute"]), 1)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.scatter(data["date"], data["compute"], s=10, alpha=0.4, label="models")
    ax.plot(data["date"], 10 ** (slope * x + intercept), color="red", label="trend")
    ax.set_yscale("log")
    ax.yaxis.set_major_formatter(FuncFormatter(axis_words))
    ax.set(title="Training compute of AI models", xlabel="Release date",
           ylabel="FLOP (log scale)")
    ax.yaxis.set_major_formatter(FuncFormatter(axis_words))
    ax.legend()
    return to_svg(fig)


def bar_chart(series, title):
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(series.index[::-1], series.values[::-1])
    ax.set(title=title, xlabel="Models")
    return to_svg(fig)
