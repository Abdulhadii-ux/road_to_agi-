"""Cleaning and feature engineering for the AI datasets."""
from pathlib import Path

import numpy as np
import pandas as pd


class DataCleaner:
    """Cleans the raw data and adds the features used later."""

    RENAME = {
        "Model": "model",
        "Publication date": "date",
        "Organization": "company",
        "Country (of organization)": "country",
        "Parameters": "parameters",
        "Training compute (FLOP)": "compute",
    }
    COMPANY_NAMES = {
        "Google DeepMind": "Google", "DeepMind": "Google",
        "Google Brain": "Google", "Google Research": "Google",
        "Meta AI": "Meta", "Facebook AI Research": "Meta",
        "Facebook": "Meta",
    }
    COUNTRY_NAMES = {
        "United States of America": "United States", "USA": "United States",
        "United Kingdom of Great Britain and Northern Ireland": "United Kingdom",
        "UK": "United Kingdom", "Korea (Republic of)": "South Korea",
        "Hong Kong SAR, China": "Hong Kong",
    }

    @staticmethod
    def _standardize(value, mapping):
        """'A,B,A' -> first organisation or country, with a standard name."""
        if pd.isna(value) or not str(value).strip():
            return "Unknown"
        text = str(value).strip()
        if text in mapping:          # names that contain commas themselves
            return mapping[text]
        first = text.split(",")[0].strip()
        return mapping.get(first, first)

    def clean_models(self, raw):
        df = raw[list(self.RENAME)].rename(columns=self.RENAME).copy()
        df["model"] = df["model"].str.strip()
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["model", "date"])
        df = df.drop_duplicates(subset=["model", "date"])

        df["company"] = df["company"].apply(self._standardize, args=(self.COMPANY_NAMES,))
        df["country"] = df["country"].apply(self._standardize, args=(self.COUNTRY_NAMES,))

        # Missing numbers stay as NaN: inventing them would distort the forecast.
        for col in ["parameters", "compute"]:
            df[col] = pd.to_numeric(df[col], errors="coerce")
            df[col] = df[col].where(df[col] > 0)

        df["year"] = df["date"].dt.year
        df["log_compute"] = np.log10(df["compute"])
        df["log_parameters"] = np.log10(df["parameters"])
        df["models_by_company"] = df.groupby("company")["model"].transform("count")
        return df.sort_values("date").reset_index(drop=True)

    def yearly_growth(self, models):
        """Median compute per year and its growth over the previous year."""
        yearly = models.groupby("year").agg(
            model_count=("model", "count"),
            median_compute=("compute", "median"))
        yearly = yearly.reindex(range(yearly.index.min(), yearly.index.max() + 1))
        yearly["model_count"] = yearly["model_count"].fillna(0).astype(int)
        yearly["compute_growth_x"] = yearly["median_compute"] / yearly["median_compute"].shift(1)
        return yearly.rename_axis("year").reset_index()

    def clean_publications(self, raw):
        df = raw.drop_duplicates(subset=["Entity", "Year"]).copy()
        value_col = [c for c in df.columns if c not in ("Entity", "Code", "Year")][0]
        df = df.rename(columns={"Entity": "country", "Year": "year",
                                value_col: "publications"})
        df["publications"] = pd.to_numeric(df["publications"], errors="coerce")
        df = df.dropna(subset=["publications"])
        return df[["country", "year", "publications"]].reset_index(drop=True)

    @staticmethod
    def export(df, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
