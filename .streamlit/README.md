# The Stars Have Aligned

Where should a finance graduate live? A galaxy-themed Streamlit site that ranks 795 US
counties by how well they fit a visitor's answers to eight "turns" of a space voyage.

FINN 43203 Financial Data Analytics I capstone, Walton College, University of Arkansas.
Built by Amy Hernandez by directing an AI agent.

## Run it

```
pip install -r requirements.txt
streamlit run app.py
```

## Files

| File | What it does |
|---|---|
| `app.py` | The website: launch scene, the eight turns, ranking, comparison, star charts, How this works |
| `scoring.py` | Factor scores (0-100), weights from the visitor's answers, and the fit score |
| `launch.py` | The pixel-art launch animation (original art drawn in code) |
| `sound.py` | Original chiptune music and sound effects, synthesized in the visitor's browser |
| `data/counties_factors.csv` | The joined county table the site reads |
| `build_data.py` | Rebuilds `data/counties_factors.csv` from the raw downloads in `data_raw/` (kept off GitHub). Needs `geopandas` |
| `make_assets.py` | Makes `assets/sky.png` and `assets/voyage_theme.wav` (original art and music) |

Sources and dates for every factor are listed on the site's **How this works** page.
