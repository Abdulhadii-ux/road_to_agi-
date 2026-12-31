"""Cleaning and feature engineering for the AI datasets."""
from pathlib import Path

import numpy as np
import pandas as pd


class DataCleaner:
    """Cleans the raw data and adds new columns (features)."""

    # raw column name -> our simple column name
    RENAME = {
        "Model": "model",
        "Publication date": "date",
        "Organization": "company",
        "Country (of organization)": "country",
        "Parameters": "parameters",
        "Training compute (FLOP)": "compute",
    }
    # different spellings of the same company or country -> one standard name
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

    def standard_name(self, value, names):
        """Give one clean name. Empty -> 'Unknown'. 'A,B' -> 'A' (first one)."""
        if pd.isna(value) or str(value).strip() == "":
            return "Unknown"
        text = str(value).strip()
        if text in names:
            return names[text]
        first = text.split(",")[0].strip()
        if first in names:
            return names[first]
        return first

    def clean_models(self, raw):
        # 1. keep only the columns we need and give them simple names
        df = raw[list(self.RENAME)].rename(columns=self.RENAME).copy()
        df["model"] = df["model"].str.strip()

        # 2. fix data types and remove bad rows
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        df = df.dropna(subset=["model", "date"])
        df = df.drop_duplicates(subset=["model", "date"])

        # 3. standardize company and country names
        companies = []
        for value in df["company"]:
            companies.append(self.standard_name(value, self.COMPANY_NAMES))
        df["company"] = companies
        countries = []
        for value in df["country"]:
            countries.append(self.standard_name(value, self.COUNTRY_NAMES))
        df["country"] = countries

        # 4. numbers: bad or zero values become empty (NaN), we don't invent values
        for column in ["parameters", "compute"]:
            df[column] = pd.to_numeric(df[column], errors="coerce")
            df.loc[df[column] <= 0, column] = np.nan

        # 5. new features
        df["year"] = df["date"].dt.year
        df["log_compute"] = np.log10(df["compute"])
        df["log_parameters"] = np.log10(df["parameters"])
        models_per_company = df["company"].value_counts()
        df["models_by_company"] = df["company"].map(models_per_company)
        return df.sort_values("date").reset_index(drop=True)

    def yearly_growth(self, models):
        """For each year: number of models, median compute, and growth vs last year."""
        rows = []
        previous = np.nan
        for year in range(models["year"].min(), models["year"].max() + 1):
            this_year = models[models["year"] == year]
            median = this_year["compute"].median()
            growth = median / previous if pd.notna(previous) else np.nan
            rows.append({"year": year, "model_count": len(this_year),
                         "median_compute": median, "compute_growth_x": growth})
            previous = median
        return pd.DataFrame(rows)

    def clean_publications(self, raw):
        df = raw.drop_duplicates(subset=["Entity", "Year"]).copy()
        value_column = None
        for column in df.columns:
            if column not in ("Entity", "Code", "Year"):
                value_column = column
                break
        df = df.rename(columns={"Entity": "country", "Year": "year",
                                value_column: "publications"})
        df["publications"] = pd.to_numeric(df["publications"], errors="coerce")
        df = df.dropna(subset=["publications"])
        return df[["country", "year", "publications"]].reset_index(drop=True)

    def export(self, df, path):
        """Save a table as a CSV file."""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(path, index=False)
