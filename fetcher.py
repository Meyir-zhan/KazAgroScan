import pystac_client
import planetary_computer
import rasterio
from rasterio.windows import from_bounds
from rasterio.warp import transform_bounds


class DataFetcher:
    def __init__(self,coordinates):
        self.coordinates = coordinates
    
    def fetch_satellite_data(self, date):
        catalog = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1")
        search = catalog.search(collections=["sentinel-2-l2a"], datetime=date, intersects=self.coordinates)

        items = search.item_collection()
        
        print(f"Found {len(items)} items.")
        if len(items) == 0:
            return None, None

        item = min(
            items,
            key = lambda x: 100 if x.properties.get("eo:cloud_cover") is None else x.properties.get("eo:cloud_cover"),
        )
        
        signed_red = planetary_computer.sign(item.assets["B04"].href)
        signed_nir = planetary_computer.sign(item.assets["B08"].href)
        geom = self.coordinates
        if geom["type"] == "Point":
            lon, lat = geom["coordinates"]
            d = 0.005  
            min_x, max_x = lon - d, lon + d
            min_y, max_y = lat - d, lat + d
        else:
            cords = self.coordinates["coordinates"][0]
            min_x = min(pt[0] for pt in cords)
            min_y = min(pt[1] for pt in cords)
            max_x = max(pt[0] for pt in cords)
            max_y = max(pt[1] for pt in cords)

        with rasterio.open(signed_red) as red_ds:
            left, bottom, right, top = transform_bounds("EPSG:4326", red_ds.crs, min_x, min_y, max_x, max_y)
            window_red = from_bounds(left, bottom, right, top, transform=red_ds.transform)
            red = red_ds.read(1, window = window_red)
            
        with rasterio.open(signed_nir) as nir_ds:
            left, bottom, right, top = transform_bounds("EPSG:4326", nir_ds.crs, min_x, min_y, max_x, max_y)
            window_nir = from_bounds(left, bottom, right, top, transform=nir_ds.transform)
            nir = nir_ds.read(1, window = window_nir)

        return red, nir
