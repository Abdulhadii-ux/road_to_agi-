"""Turn big numbers into words, for example 1.2e9 -> '1.2 billion'."""
import pandas as pd

NAMES = [(1e36, "undecillion"), (1e33, "decillion"), (1e30, "nonillion"),
         (1e27, "octillion"), (1e24, "septillion"), (1e21, "sextillion"),
         (1e18, "quintillion"), (1e15, "quadrillion"), (1e12, "trillion"),
         (1e9, "billion"), (1e6, "million"), (1e3, "thousand")]


def words(value):
    if pd.isna(value):
        return ""
    value = float(value)
    for size, name in NAMES:
        if abs(value) >= size:
            number = f"{value / size:.1f}".rstrip("0").rstrip(".")
            return f"{number} {name}"
    return f"{value:,.0f}"
