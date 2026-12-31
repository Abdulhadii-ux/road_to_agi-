"""AGI Radar: the Streamlit web interface."""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.animation import save_race
from src.charts import StaticCharts
from src.data_cleaner import DataCleaner
from src.data_loader import DataLoader
from src.forecaster import Forecaster
from src.milestones import MilestoneChecker, frontier_models
from src.trend_analyzer import TrendAnalyzer

LABELS = {"compute": "Training compute (FLOP)", "parameters": "Parameters"}


class Dashboard:
    def __init__(self, data_dir="data/raw"):
        self.loader, self.cleaner = DataLoader(data_dir), DataCleaner()

    def run(self):
        st.set_page_config(page_title="AGI Radar", page_icon="📡", layout="wide")
        st.title("📡 AGI Radar")
        st.caption("How fast is AI moving, and where could it be heading?")
        try:
            upload = st.sidebar.file_uploader("Import a models CSV (optional)", type="csv")
            choice = st.sidebar.radio("Dataset", ["Notable models", "All models"])
            dataset = "all" if choice == "All models" else "notable"
            raw = pd.read_csv(upload) if upload else self.loader.load_models(dataset)
            self.models = self.cleaner.clean_models(raw)
            self.publications = self.cleaner.clean_publications(
                self.loader.load_publications())
        except (FileNotFoundError, ValueError, KeyError) as error:
            st.error(f"Could not load data: {error}")
            return
        pages = {"Overview": self.overview, "Explore": self.explore,
                 "Forecast": self.forecast, "Milestones": self.milestones,
                 "About": self.about}
        pages[st.sidebar.radio("Page", list(pages))]()

    def overview(self):
        analyzer = TrendAnalyzer(self.models)
        months = analyzer.doubling_time_months()
        countries = analyzer.top("country", 1)
        a, b, c = st.columns(3)
        a.metric("Compute doubles every", f"{months:.1f} months" if months else "n/a")
        b.metric("Notable models", f"{len(self.models):,}")
        c.metric("Leading country", countries.index[0] if len(countries) else "n/a")
        st.caption("Doubling time is the trend for a typical model over all years.")
        world = self.publications[self.publications["country"] == "World"]
        st.plotly_chart(px.line(world, x="year", y="publications", markers=True,
                                title="AI publications per year (World)"))

    def explore(self):
        data = self.models
        low, high = int(data["year"].min()), int(data["year"].max())
        if low < high:
            start, end = st.sidebar.slider("Years", low, high, (low, high))
            data = data[data["year"].between(start, end)]
        for column in ["company", "country"]:
            chosen = st.sidebar.multiselect(column.title(), sorted(self.models[column].unique()))
            if chosen:
                data = data[data[column].isin(chosen)]
        if data.empty:
            st.warning("No models match these filters.")
            return
        column = st.radio("Measure", list(LABELS), format_func=LABELS.get, horizontal=True)
        st.plotly_chart(px.scatter(data, x="date", y=column, color="country",
                                   hover_name="model", hover_data=["company"],
                                   log_y=True, labels=LABELS))
        st.dataframe(data)
        st.download_button("Export filtered data (CSV)", data.to_csv(index=False),
                           "filtered_models.csv", "text/csv")
        if st.button("Create static charts (PNG) and race animation"):
            paths = StaticCharts(TrendAnalyzer(data)).save_all(self.publications)
            gif = save_race(data)
            if gif:
                st.image(str(gif))
            for path in paths:
                st.image(str(path))

    def _range_chart(self, table, title):
        fig = go.Figure()
        for column, fill in [("high", None), ("low", "tonexty"), ("estimate", None)]:
            fig.add_scatter(x=table["year"], y=table[column], name=column, fill=fill)
        fig.update_layout(title=title, yaxis_type="log")
        st.plotly_chart(fig)

    def forecast(self):
        column = st.radio("Measure", list(LABELS), format_func=LABELS.get, horizontal=True)
        end = st.slider("Forecast up to", 2028, 2035, 2030)
        try:
            forecaster = Forecaster(self.models, column)
        except ValueError as error:
            st.warning(str(error))
            return
        table = forecaster.forecast(end)
        self._range_chart(table, f"{LABELS[column]}: typical model, approx. 95% range")
        result = forecaster.evaluate()
        st.write(f"Test on newest data: R² = {result['r2']:.2f}, "
                 f"MAE = {result['mae_log10']:.2f} (log10 units)")
        st.dataframe(table)
        st.download_button("Export forecast (CSV)", table.to_csv(index=False),
                           "forecast.csv", "text/csv")

    def milestones(self):
        speed = st.slider("What if? Growth speed compared with today", 0.25, 2.0, 1.0, 0.25)
        frontier = frontier_models(self.models)
        try:
            forecast = Forecaster(frontier).forecast(2035)
        except ValueError as error:
            st.warning(str(error))
            return
        checker = MilestoneChecker(forecast, frontier["compute"].max())
        self._range_chart(checker.what_if(speed), "Largest model per year (compute)")
        st.table(checker.check(speed))
        st.info("Milestone levels are examples chosen by our group. Reaching one "
                "does not mean AGI has arrived.")

    def about(self):
        st.markdown("""
**Data:** Epoch AI, Data on AI Models (CC BY); Our World in Data / CSET publications (CC BY).

**Method:** linear regression on log10 values, assuming growth stays exponential.

**Limits:** many models have missing values, recent years can be incomplete,
and past trends may not continue.
""")
