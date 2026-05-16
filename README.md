# University of Mandalay Interactive Web Map

An interactive web map built with **Python**, **Folium**, **GeoPandas**, **OSMnx**, and **OpenStreetMap** data. The map is centered on the **University of Mandalay** and visualizes the campus area, nearby walking paths, a 500-meter campus buffer, and student amenities.

This repository is designed so the generated HTML map can be published as a static web page using **GitHub Pages**.

## Live Map

After deploying with GitHub Pages, add your live site URL here:

```text
https://YOUR-GITHUB-USERNAME.github.io/YOUR-REPOSITORY-NAME/
```

## Project Features

The generated web map includes:

- A Folium map centered on the University of Mandalay.
- A semi-transparent green polygon showing the university campus.
- A 500-meter buffer zone around the campus.
- Local walking paths displayed in subtle dark gray.
- Student amenity markers collected from OpenStreetMap.
- Orange markers for amenities inside or touching the 500-meter buffer.
- Blue markers for amenities outside the 500-meter buffer.
- Marker popups showing each amenity's name and amenity type.
- Layer controls for toggling map layers.
- Fullscreen and measurement controls.

## Repository Contents

```text
.
├── README.md
├── requirements.txt
├── create_university_of_mandalay_map.py
└── university_of_mandalay_map.html
```

### File Descriptions

| File | Description |
| --- | --- |
| `create_university_of_mandalay_map.py` | Main Python script that downloads map data, styles layers, creates amenity markers, and saves the Folium web map. |
| `requirements.txt` | Python dependencies required to generate the map. |
| `university_of_mandalay_map.html` | Generated interactive map file. This is the file you can publish with GitHub Pages. |
| `README.md` | Project documentation. |

## Data Sources

This project uses data from **OpenStreetMap** through the `osmnx` Python package.

The script downloads:

- the University of Mandalay campus polygon,
- nearby pedestrian-friendly ways and walking paths,
- student-related amenities such as cafes, restaurants, libraries, ATMs, clinics, toilets, parking areas, transport facilities, and other useful services.

Because OpenStreetMap is community-maintained, the availability and accuracy of features may vary depending on the completeness of local OSM data.

## Map Styling

| Map Element | Style |
| --- | --- |
| Campus polygon | Semi-transparent green fill with darker green outline |
| 500 m buffer | Light orange transparent fill with dashed orange outline |
| Walking paths | Subtle dark gray lines |
| Amenities inside 500 m buffer | Orange markers |
| Amenities outside 500 m buffer | Blue markers |

## Requirements

You need Python installed on your computer. The project was tested with Python 3.13, but it should also work with recent Python 3 versions supported by the listed packages.

Python packages used:

- `folium`
- `geopandas`
- `osmnx`
- `pandas`
- `shapely`

## Local Setup

Clone the repository:

```bash
git clone https://github.com/YOUR-GITHUB-USERNAME/YOUR-REPOSITORY-NAME.git
cd YOUR-REPOSITORY-NAME
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

## Generate the Web Map

Run the Python script:

```bash
python create_university_of_mandalay_map.py
```

This creates or updates:

```text
university_of_mandalay_map.html
```

Open the generated HTML file in your browser to view the map locally.

## Deploying with GitHub Pages

GitHub Pages can host static files such as HTML, CSS, and JavaScript. Since Folium exports the map as a standalone HTML file, it can be deployed directly.

### Option 1: Deploy as `index.html` Recommended

GitHub Pages automatically serves `index.html` as the homepage of your site. For the cleanest deployment URL, copy or rename the generated map file:

```bash
cp university_of_mandalay_map.html index.html
```

On Windows PowerShell, you can use:

```powershell
Copy-Item university_of_mandalay_map.html index.html
```

Then commit and push the files:

```bash
git add README.md requirements.txt create_university_of_mandalay_map.py university_of_mandalay_map.html index.html
git commit -m "Add University of Mandalay interactive web map"
git push origin main
```

Enable GitHub Pages:

1. Open your repository on GitHub.
2. Go to **Settings**.
3. Select **Pages** from the left sidebar.
4. Under **Build and deployment**, choose **Deploy from a branch**.
5. Select the `main` branch.
6. Select the root folder `/`.
7. Click **Save**.

Your map should become available at:

```text
https://YOUR-GITHUB-USERNAME.github.io/YOUR-REPOSITORY-NAME/
```

### Option 2: Keep the Original HTML Filename

If you do not rename the file to `index.html`, the map can still be accessed directly at:

```text
https://YOUR-GITHUB-USERNAME.github.io/YOUR-REPOSITORY-NAME/university_of_mandalay_map.html
```

## Recommended GitHub Pages Workflow

A simple workflow is:

1. Edit or improve `create_university_of_mandalay_map.py`.
2. Run the script locally.
3. Confirm that `university_of_mandalay_map.html` looks correct.
4. Copy it to `index.html` if you want GitHub Pages to serve it as the homepage.
5. Commit and push the updated files.
6. GitHub Pages publishes the latest version.

Example commands:

```bash
python create_university_of_mandalay_map.py
cp university_of_mandalay_map.html index.html
git add .
git commit -m "Update web map"
git push origin main
```

## Customization

You can customize the map by editing constants near the top of `create_university_of_mandalay_map.py`.

### Change the Map Center

Edit:

```python
UNIVERSITY_OF_MANDALAY_CENTER = (21.9588, 96.0891)
```

The coordinate order is:

```text
(latitude, longitude)
```

### Change the Search Radius

Edit:

```python
SEARCH_RADIUS_METERS = 1400
```

Increasing this value downloads more surrounding features, but it may also make the script slower.

### Change the Buffer Distance

Edit:

```python
BUFFER_METERS = 500
```

This controls the distance used to classify amenities as inside or outside the buffer zone.

### Change Amenity Types

Edit the `AMENITY_TAGS` list in the Python script to include more or fewer OpenStreetMap amenity categories.

For example, you can add or remove values such as:

```python
"cafe",
"restaurant",
"library",
"atm",
"pharmacy",
"clinic"
```

### Change Walking Path Types

Edit the `WALKING_PATH_TAGS` list to control which OpenStreetMap highway types are displayed as walking paths.

## Notes on OpenStreetMap Data

The map depends on live OpenStreetMap data at generation time. This means:

- You need an internet connection when running the Python script for the first time.
- Map features may change as OpenStreetMap contributors update the data.
- Some amenities may not have names in OpenStreetMap. These are labeled as `Unnamed amenity`.
- If the campus polygon cannot be found from OpenStreetMap geocoding, the script uses a fallback circular campus area around the configured campus center.

## Troubleshooting

### `ModuleNotFoundError`

Install the dependencies again:

```bash
python -m pip install -r requirements.txt
```

### No amenities appear on the map

Possible reasons:

- OpenStreetMap has limited amenity data near the campus.
- The search radius is too small.
- The Overpass API request failed temporarily.

Try increasing:

```python
SEARCH_RADIUS_METERS = 1400
```

### The map is not updating on GitHub Pages

Try the following:

1. Confirm that the updated HTML file was committed and pushed.
2. Wait a few minutes for GitHub Pages to rebuild.
3. Refresh your browser with cache disabled.
4. If using the homepage URL, confirm that `index.html` exists in the selected GitHub Pages branch and folder.

### Overpass API errors

OSMnx uses the Overpass API to download OpenStreetMap features. The API may occasionally be slow or unavailable. If this happens, wait a few minutes and run the script again.

## Attribution

Map data © OpenStreetMap contributors.

This project uses OpenStreetMap data through OSMnx. When publishing the map, keep the default Folium/OpenStreetMap attribution visible on the map.

## License

Add your preferred license before publishing the repository. Common options include:

- MIT License
- Apache License 2.0
- Creative Commons licenses for documentation or map outputs

If you are unsure, the MIT License is a common choice for small open-source code projects.

## Author

Add your name, affiliation, or contact information here.
