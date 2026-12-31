import pandas as pd
from streamlit.testing.v1 import AppTest

from src.data_cleaner import DataCleaner


def script(data_dir):
    from src.dashboard import Dashboard
    Dashboard(data_dir).run()


def test_all_pages(tmp_path):
    rows = [[f"M{i}", f"{2012 + i % 14}-03-01", "Meta", "China", 1e8 * (i + 1),
             1e18 * 2 ** (i % 14)] for i in range(56)]
    for name in ["models.csv", "all_models.csv"]:
        pd.DataFrame(rows, columns=list(DataCleaner.RENAME)).to_csv(
            tmp_path / name, index=False)
    pd.DataFrame({"Entity": ["World"] * 2, "Year": [2020, 2021], "n": [1, 2]}).to_csv(
        tmp_path / "publications.csv", index=False)
    app = AppTest.from_function(script, args=(str(tmp_path),), default_timeout=60).run()
    for page in ["Overview", "Explore", "Forecast", "Milestones", "About"]:
        app.sidebar.radio[1].set_value(page).run()
        assert not app.exception and not app.error, page
    app.sidebar.radio[0].set_value("All models").run()
    assert not app.exception and not app.error
