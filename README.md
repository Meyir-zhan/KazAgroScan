# KazAgroScan

Interactive satellite crop-health dashboard built with Python and Streamlit. Users draw a rectangle on a map, select a date range, and view calculated NDVI (Normalized Difference Vegetation Index) metrics and heatmaps from Sentinel-2 Level-2A imagery via Microsoft Planetary Computer.

## Live Demo
- App: https://kazagroscan.streamlit.app/

## Project Structure
- `app.py` — Streamlit UI, Folium map rectangle drawing, date range controls, caching, metrics, and Plotly heatmap.
- `fetcher.py` — `DataFetcher` class that queries the Planetary Computer STAC catalog for `sentinel-2-l2a`, selects the lowest-cloud-cover scene, and reads cropped Red (`B04`) and NIR (`B08`) windows via `rasterio`.
- `analyzer.py` — `DataAnalyzer` class that computes pixel-wise NDVI safely using `numpy` while masking invalid/non-positive values with `NaN`.

## Run Locally
```bash
pip install -r requirements.txt
python -m streamlit run app.py
