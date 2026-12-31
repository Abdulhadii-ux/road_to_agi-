"""Download the real datasets into data/raw/. Run once: python download_data.py"""
from pathlib import Path
from urllib.request import Request, urlopen

RAW_DIR = Path(__file__).parent / "data" / "raw"
OWID = "https://ourworldindata.org/grapher/"
SOURCES = {
    "models.csv": "https://epoch.ai/data/notable_ai_models.csv",
    "all_models.csv": "https://epoch.ai/data/all_ai_models.csv",
    "publications.csv": OWID + "annual-scholarly-publications-on-artificial-intelligence.csv"
                        "?v=1&csvType=full&useColumnShortNames=false",
}


def download(url, path):
    request = Request(url, headers={"User-Agent": "COMP212L student project"})
    with urlopen(request, timeout=60) as response:
        path.write_bytes(response.read())


if __name__ == "__main__":
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for name, url in SOURCES.items():
        print(f"Downloading {name} ...")
        download(url, RAW_DIR / name)
    print("Done.")
