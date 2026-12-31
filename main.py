"""Load, clean and save both datasets."""
from src.animation import save_race
from src.charts import StaticCharts
from src.data_cleaner import DataCleaner
from src.data_loader import DataLoader
from src.forecaster import Forecaster
from src.milestones import MilestoneChecker, frontier_models
from src.trend_analyzer import TrendAnalyzer

loader, cleaner = DataLoader(), DataCleaner()
models = cleaner.clean_models(loader.load_models())
publications = cleaner.clean_publications(loader.load_publications())
yearly = cleaner.yearly_growth(models)

for name, df in [("models_clean", models), ("publications_clean", publications),
                 ("yearly_growth", yearly)]:
    cleaner.export(df, f"data/processed/{name}.csv")
    print(f"\n{name}: {len(df)} rows")
    print(df.tail())

print("\nTop companies:")
print(models["company"].value_counts().head(10))
print("\nCountries:")
print(models["country"].value_counts().head(10))

analyzer = TrendAnalyzer(models)
for column in ["compute", "parameters"]:
    print(f"\n{column}: growth per year (x) = {analyzer.annual_growth_factor(column)}, "
          f"doubling time (months) = {analyzer.doubling_time_months(column)}")
for path in StaticCharts(analyzer).save_all(publications):
    print("Saved", path)

for column in ["compute", "parameters"]:
    forecaster = Forecaster(models, column)
    print(f"\n{column} test results:", forecaster.evaluate())
    table = forecaster.forecast()
    print(table.to_string(index=False))
    cleaner.export(table, f"data/processed/forecast_{column}.csv")

frontier = frontier_models(models)
checker = MilestoneChecker(Forecaster(frontier).forecast(end_year=2035),
                           frontier["compute"].max())
print("\nFrontier model test results:", Forecaster(frontier).evaluate())
for speed in [0.5, 1.0, 2.0]:
    print(f"\nMilestones at {speed}x the current trend:")
    print(checker.check(speed).to_string(index=False))

save_race(models)
print("Saved charts/race.gif")
