import numpy as np
import fetcher 
import analyzer

geometry = {
    "type": "Polygon",
    "coordinates": [[
        [68.0, 51.0],
        [68.1, 51.0],
        [68.1, 51.1],
        [68.0, 51.1],
        [68.0, 51.0],
    ]],
}

fetch = fetcher.DataFetcher(geometry) 
date = "2025-07-01/2025-07-15"
red,nir = fetch.fetch_satellite_data(date)

if red is None or nir is None or red.size == 0 or nir.size == 0:
    raise ValueError ("No data or something like that, try different range or something ")

ndvi = analyzer.DataAnalyzer(red,nir).calculate_ndvi()

valid_mask = ~np.isnan(ndvi)
print("Red shape: ", red.shape)
print("NIR shape: ", nir.shape)
print("Valid pixels: ", np.sum(valid_mask))
print("Mean ndvi: ", np.nanmean(ndvi))
