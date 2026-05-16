"""Create an interactive Folium map centered on the University of Mandalay.

The script downloads OpenStreetMap data for:
- the University of Mandalay campus polygon,
- nearby walking paths / pedestrian-accessible ways,
- student amenities.

It then writes an HTML map to ``university_of_mandalay_map.html``.
"""

from __future__ import annotations

from pathlib import Path

import folium
import geopandas as gpd
import osmnx as ox
import pandas as pd
from folium.plugins import Fullscreen, MeasureControl
from shapely.geometry import Point
from shapely.ops import unary_union

# Approximate campus center used for map centering and as a fallback if OSM
# geocoding does not return a polygon.
UNIVERSITY_OF_MANDALAY_CENTER = (21.9588, 96.0891)  # latitude, longitude
SEARCH_RADIUS_METERS = 1400
BUFFER_METERS = 500
OUTPUT_HTML = Path("university_of_mandalay_map.html")

# Amenity types commonly useful to students. Add/remove values as needed.
AMENITY_TAGS = {
    "amenity": [
        "cafe",
        "restaurant",
        "fast_food",
        "food_court",
        "drinking_water",
        "library",
        "bank",
        "atm",
        "pharmacy",
        "clinic",
        "hospital",
        "doctors",
        "dentist",
        "bicycle_parking",
        "parking",
        "bus_station",
        "taxi",
        "post_office",
        "place_of_worship",
        "toilets",
        "marketplace",
        "community_centre",
    ]
}

WALKING_PATH_TAGS = {
    "highway": [
        "footway",
        "path",
        "pedestrian",
        "steps",
        "cycleway",
        "track",
        "living_street",
        "residential",
        "service",
    ]
}


def _to_web_mercator(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Return a GeoDataFrame in WGS84, which Folium expects."""
    if gdf.empty:
        return gdf
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    return gdf.to_crs("EPSG:4326")


def get_campus_polygon() -> gpd.GeoDataFrame:
    """Fetch the campus polygon from OSM, falling back to a 500 m circle."""
    queries = [
        "University of Mandalay, Mandalay, Myanmar",
        "Mandalay University, Mandalay, Myanmar",
    ]

    for query in queries:
        try:
            campus = ox.geocode_to_gdf(query)
            campus = campus[campus.geometry.notna() & ~campus.geometry.is_empty]
            campus = campus[campus.geometry.type.isin(["Polygon", "MultiPolygon"])]
            if not campus.empty:
                return _to_web_mercator(campus[["geometry"]].copy())
        except Exception as exc:
            print(f"OSM geocoding failed for {query!r}: {exc}")

    print(
        "Using fallback circular campus area because no OSM campus polygon was found."
    )
    center = gpd.GeoDataFrame(
        geometry=[
            Point(UNIVERSITY_OF_MANDALAY_CENTER[1], UNIVERSITY_OF_MANDALAY_CENTER[0])
        ],
        crs="EPSG:4326",
    )
    fallback_polygon = ox.projection.project_gdf(center).buffer(500).to_crs("EPSG:4326")
    return gpd.GeoDataFrame(geometry=fallback_polygon, crs="EPSG:4326")


def get_walking_paths() -> gpd.GeoDataFrame:
    """Download nearby pedestrian-friendly ways from OSM."""
    try:
        paths = ox.features_from_point(
            UNIVERSITY_OF_MANDALAY_CENTER,
            tags=WALKING_PATH_TAGS,
            dist=SEARCH_RADIUS_METERS,
        )
    except Exception as exc:
        print(f"Could not download walking paths: {exc}")
        return gpd.GeoDataFrame(geometry=[], crs="EPSG:4326")

    paths = paths[paths.geometry.type.isin(["LineString", "MultiLineString"])]
    return _to_web_mercator(paths[["geometry"]].copy())


def get_student_amenities() -> gpd.GeoDataFrame:
    """Download nearby student amenities from OSM and convert them to points."""
    try:
        amenities = ox.features_from_point(
            UNIVERSITY_OF_MANDALAY_CENTER,
            tags=AMENITY_TAGS,
            dist=SEARCH_RADIUS_METERS,
        )
    except Exception as exc:
        print(f"Could not download amenities: {exc}")
        return gpd.GeoDataFrame(
            columns=["name", "amenity", "geometry"], crs="EPSG:4326"
        )

    if amenities.empty:
        return gpd.GeoDataFrame(
            columns=["name", "amenity", "geometry"], crs="EPSG:4326"
        )

    amenities = amenities.reset_index(drop=True)
    amenities["geometry"] = amenities.geometry.representative_point()
    if "name" not in amenities.columns:
        amenities["name"] = pd.Series("Unnamed amenity", index=amenities.index)
    if "amenity" not in amenities.columns:
        amenities["amenity"] = pd.Series("amenity", index=amenities.index)
    amenities["name"] = amenities["name"].fillna("Unnamed amenity")
    amenities["amenity"] = amenities["amenity"].fillna("amenity")
    return _to_web_mercator(amenities[["name", "amenity", "geometry"]].copy())


def add_campus_and_buffer(
    fmap: folium.Map,
    campus: gpd.GeoDataFrame,
) -> gpd.GeoDataFrame:
    """Add the campus polygon and return its 500 m buffer as WGS84 geometry."""
    campus_union = unary_union(campus.geometry)
    campus_projected = gpd.GeoSeries([campus_union], crs="EPSG:4326")
    campus_projected = ox.projection.project_gdf(
        gpd.GeoDataFrame(geometry=campus_projected)
    )
    buffer_projected = campus_projected.buffer(BUFFER_METERS)
    buffer_wgs84 = gpd.GeoDataFrame(
        geometry=buffer_projected, crs=campus_projected.crs
    ).to_crs("EPSG:4326")

    folium.GeoJson(
        campus,
        name="University campus",
        style_function=lambda _: {
            "fillColor": "#2ca25f",
            "color": "#006d2c",
            "weight": 2,
            "fillOpacity": 0.45,
        },
        tooltip="University of Mandalay campus",
    ).add_to(fmap)

    folium.GeoJson(
        buffer_wgs84,
        name="500 m campus buffer",
        style_function=lambda _: {
            "fillColor": "#fdae6b",
            "color": "#e6550d",
            "weight": 1,
            "fillOpacity": 0.08,
            "dashArray": "5, 5",
        },
        tooltip="500 m buffer zone",
    ).add_to(fmap)

    return buffer_wgs84


def add_walking_paths(fmap: folium.Map, paths: gpd.GeoDataFrame) -> None:
    """Add subtle dark-gray walking paths to the map."""
    if paths.empty:
        return

    folium.GeoJson(
        paths,
        name="Local walking paths",
        style_function=lambda _: {
            "color": "#3a3a3a",
            "weight": 2,
            "opacity": 0.45,
        },
    ).add_to(fmap)


def add_amenity_markers(
    fmap: folium.Map,
    amenities: gpd.GeoDataFrame,
    buffer_zone: gpd.GeoDataFrame,
) -> None:
    """Add orange markers inside the 500 m buffer and blue markers outside it."""
    if amenities.empty:
        return

    buffer_union = unary_union(buffer_zone.geometry)
    marker_group = folium.FeatureGroup(name="Student amenities", show=True)

    for _, row in amenities.iterrows():
        point = row.geometry
        inside_buffer = point.within(buffer_union) or point.touches(buffer_union)
        color = "orange" if inside_buffer else "blue"
        amenity_name = str(row.get("name", "Unnamed amenity"))
        amenity_type = str(row.get("amenity", "amenity"))

        popup_html = f"<strong>{amenity_name}</strong><br>Amenity type: {amenity_type}"
        folium.Marker(
            location=[point.y, point.x],
            popup=folium.Popup(popup_html, max_width=260),
            tooltip=f"{amenity_name} ({amenity_type})",
            icon=folium.Icon(color=color, icon="info-sign"),
        ).add_to(marker_group)

    marker_group.add_to(fmap)


def build_map() -> folium.Map:
    campus = get_campus_polygon()
    paths = get_walking_paths()
    amenities = get_student_amenities()

    fmap = folium.Map(
        location=UNIVERSITY_OF_MANDALAY_CENTER,
        zoom_start=16,
        tiles="CartoDB positron",
        control_scale=True,
    )

    add_walking_paths(fmap, paths)
    buffer_zone = add_campus_and_buffer(fmap, campus)
    add_amenity_markers(fmap, amenities, buffer_zone)

    folium.LayerControl(collapsed=False).add_to(fmap)
    Fullscreen(position="topright").add_to(fmap)
    MeasureControl(position="topleft", primary_length_unit="meters").add_to(fmap)

    return fmap


if __name__ == "__main__":
    ox.settings.use_cache = True
    ox.settings.log_console = True
    map_object = build_map()
    map_object.save(OUTPUT_HTML)
    print(f"Saved interactive map to {OUTPUT_HTML.resolve()}")
