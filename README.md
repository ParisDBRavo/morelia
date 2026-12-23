# Morelia en 3D

**[Open the live site](https://parisdbravo.github.io/morelia/)**

A 3D map of Morelia, Michoacán, that runs in the browser: 153,187 buildings on their real streets and terrain, with the city's landmarks modelled in Blender. You can fly over it, walk through it or follow a guided tour, and change the time of day.

The cathedral has the most detail. Its reliefs, saints, coats of arms and doors are carved figure by figure.

## Run it

It is a static site with no build step. Any web server will do:

```
python -m http.server --directory docs
```

Then open http://localhost:8000. It needs an internet connection for three.js and the fonts, which load from a CDN.

## What is here

| Folder | Contents |
| --- | --- |
| `docs/` | The website, about 17 MB |
| `models/` | The landmarks as `.glb` files, which open in Blender |
| `scripts/` | Everything that downloads the map data, builds the city and models the landmarks |
| `data/` | Two small measurement files. The raw downloads are not in the repository |

## Rebuild

You need Python 3 with `numpy`, `pillow`, `shapely`, `scipy`, `duckdb` and `rasterio`, plus Blender 5.3. Run everything from the project folder.

1. The landmarks do not need the raw data. This rebuilds the cathedral and refreshes the site:

   ```
   BLENDER="/path/to/blender" bash scripts/build_models.sh catedral
   python scripts/8_pack.py
   ```

2. The numbered scripts, `1_` to `8_`, rebuild the city from its sources, in that order (`6_` uses `infill.py` and `zoo.py`; run `zoo_data.py` once before them). The OpenStreetMap extract comes from `scripts/osm_query.txt`, run on an Overpass server and saved as `data/osm.json`.

`scripts/preview_reliefs.py` renders the cathedral carvings on their own.

## How accurate it is

- Streets, building outlines and terrain come from map data. Most building heights are estimates from satellite images.
- The footprint maps miss many buildings in the historic centre. `scripts/infill.py` adds about 2,100 where the satellite heights show one standing: the height is measured, but the plot lines and courtyards are guesses.
- In the zoo, paths and lake come from OpenStreetMap, trees from a satellite canopy map, and species are placed by area following the zoo's visitor map. Enclosure outlines and animal positions are approximate, and the lake was levelled by hand because the elevation data tilts it.
- The landmarks were modelled by eye from photographs, not scanned or surveyed.
- The cathedral reliefs follow the subjects and layout seen in the photographs, but individual figures are an interpretation. The Virgin of Guadalupe on the east door and the coats of arms follow clear photographs. The Saint Joseph relief on the west door is the least certain.
- Ordinary houses have generated façades.

## Sources

- Streets, parks and names: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL
- Buildings: [Overture Maps](https://overturemaps.org), with data from OpenStreetMap, Microsoft and Google Open Buildings, ODbL
- Heights: [Open Buildings 2.5D Temporal](https://sites.research.google/gr/open-buildings/temporal/), Google, CC BY 4.0
- Zoo trees: [High Resolution Canopy Height Maps](https://registry.opendata.aws/dataforgood-fb-forests/), Meta and World Resources Institute, CC BY 4.0
- Zoo layout: [visitor map of Parque Zoológico Benito Juárez](https://zoomorelia.michoacan.gob.mx/), used as reference
- Terrain: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/)
- Subjects of the cathedral reliefs: [Anales del Instituto de Investigaciones Estéticas, UNAM](https://www.analesiie.unam.mx/index.php/analesiie/article/download/1402/1389/1407)
- Photographs used as reference: see [CREDITS.md](CREDITS.md)

The city data in `docs/data` and `docs/pack` is derived from OpenStreetMap and Overture, so the ODbL applies to it.
