import streamlit as st
import plotly.express as px
import numpy as np
import fetcher
import analyzer
import folium 
import datetime
from folium.plugins import Draw
from streamlit_folium import st_folium 

m = folium.Map(location=[48.0, 68.0], zoom_start=4)
Draw(export=False, 
     draw_options= {
        "polyline": False,
        "polygon": True,
        "circle": False,
        "marker": False,
        "circlemarker": False,
        "rectangle": True,
     }
     ).add_to(m)
map_data = st_folium(m, width=700, height=450)


start_date = st.sidebar.date_input(
    'Select the starting date',
    value = datetime.date.today() - datetime.timedelta(days=7),
    min_value = datetime.date(2020, 1, 1),
    max_value = datetime.date.today(),
)
end_date = st.sidebar.date_input(
    'Select the end date',
    value = datetime.date.today(),
    min_value = datetime.date(2020, 1, 1),
    max_value = datetime.date.today(),    
)

if start_date >= end_date:
    st.warning("Select the range")
    st.stop()

@st.cache_data
def get_data_from_api(date, geometry):
    fetch = fetcher.DataFetcher(geometry)
    red, nir = fetch.fetch_satellite_data(date)
    return red, nir

if st.button('Analyze Crop'):
    if map_data and map_data["all_drawings"] and len(map_data["all_drawings"]) > 0:
        geometry = map_data["all_drawings"][-1]["geometry"]
        if not geometry or geometry.get("type") != "Polygon":
            st.warning("Draw a rectangular shape first")
            st.stop()
        date_str = f"{start_date.isoformat()}/{end_date.isoformat()}"
        try:
            st.write("DEBUG geometry:", geometry)
            st.write("DEBUG type:", type(geometry))
            red, nir = get_data_from_api(date_str, geometry)
            red, nir = get_data_from_api(date_str, geometry)
        except Exception:
            st.warning("Could not reach the satellite service right now. Please try again.")
            st.stop()

        if red is None or nir is None:
            st.warning("No satellite data found for this location and date.  "
                        " Try another date or draw a larger area on the map.")
            st.stop()

        if red.size == 0 or nir.size == 0:
            st.warning("Draw a bigger box")
            st.stop()
        
        analyzer_instance = analyzer.DataAnalyzer(red, nir)
        ndvi = analyzer_instance.calculate_ndvi()

        if np.any(~np.isnan(ndvi)):
            st.write("NVDI Calculation is complete")
            st.write(f"NDVI Shape: {ndvi.shape}")

            if ndvi.shape[0] > 0 and ndvi.shape[1] > 0 :
                col1, col2, col3 = st.columns(3)
                col1.metric("Mean NDVI", f"{np.nanmean(ndvi):.2f}")
                col2.metric("Min NDVI", f"{np.nanmin(ndvi):.2f}")
                col3.metric("Max NDVI", f"{np.nanmax(ndvi):.2f}")

                fig = px.imshow(ndvi, color_continuous_scale='RdYlGn', range_color=[-1,1],) 
                st.plotly_chart(fig)
            else:
                st.write("There is no data")
        else:
            st.warning("No valid NDVI pixels found for this selection.")
        
    else:
        st.warning("Draw a shape on the map first.")
    
    
