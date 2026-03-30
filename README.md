# qgis-snippets

A curated collection of reusable **PyQGIS** code snippets for everyday GIS workflows in QGIS 3.x.
Each snippet is self-contained and runs directly in the **QGIS Python Console**.

---

## Contents

| File | Description |
|---|---|
| `snippets/layer_management.py` | Load layers from GPKG, remove duplicates, set CRS, group by prefix |
| `snippets/export_tools.py` | Export to GPKG, batch SHP export, save attribute table to Excel |
| `snippets/crs_utils.py` | Check CRS of all layers, reproject to EPSG:25832, list wrong CRS |
| `snippets/attribute_tools.py` | Calculate geometry fields, bulk find & replace, copy fields between layers |
| `example_data/sample.gpkg` | Minimal GeoPackage with sample data for testing |

---

## Requirements

- **QGIS 3.x** (tested with QGIS 3.28 LTR and 3.34)
- Python 3.x (bundled with QGIS)
- `openpyxl` for Excel export: install via **Plugins → Python Console** → `pip install openpyxl`

---

## How to Use

### Option A — Copy & Paste into QGIS Python Console

1. Open QGIS
2. Go to **Plugins → Python Console** (or press `Ctrl+Alt+P`)
3. Copy any function from the snippet files
4. Paste into the console and call the function

### Option B — Load as Script

1. Open the **Script Editor** in the Python Console (icon: paper + pencil)
2. Open the desired `.py` file
3. Run with **F5** or the Run button
4. Call the functions in the console below

### Option C — Import in your Plugin

```python
# In your plugin code:
import sys
sys.path.append("/path/to/qgis-snippets/snippets")

from layer_management import load_all_layers_from_gpkg
from export_tools import export_all_layers_to_gpkg
```

---

## Quick Examples

```python
# Load all layers from a GeoPackage
from snippets.layer_management import load_all_layers_from_gpkg
layers = load_all_layers_from_gpkg("C:/data/my_project.gpkg")

# Export all project layers to one GPKG
from snippets.export_tools import export_all_layers_to_gpkg
export_all_layers_to_gpkg("C:/export/backup.gpkg")

# Find layers with wrong CRS
from snippets.crs_utils import list_layers_with_wrong_crs
wrong = list_layers_with_wrong_crs(25832)

# Calculate line length into new field
from snippets.attribute_tools import calculate_geometry_field
calculate_geometry_field("Pipelines", "length_m", "length")
```

---

## Screenshot

> *(Screenshot placeholder — add a screenshot of the snippets running in the QGIS Python Console)*

![QGIS Python Console](docs/screenshot_placeholder.png)

---

## License

MIT License — free to use, modify, and distribute.

---

---

# qgis-snippets (Deutsch)

Eine Sammlung wiederverwendbarer **PyQGIS**-Codeschnipsel für den täglichen GIS-Workflow in QGIS 3.x.
Jedes Snippet ist eigenständig und läuft direkt in der **QGIS Python-Konsole**.

---

## Inhalt

| Datei | Beschreibung |
|---|---|
| `snippets/layer_management.py` | Layer aus GPKG laden, Duplikate entfernen, CRS setzen, nach Präfix gruppieren |
| `snippets/export_tools.py` | Export nach GPKG, Batch-SHP-Export, Attributtabelle nach Excel speichern |
| `snippets/crs_utils.py` | CRS aller Layer prüfen, auf EPSG:25832 reprojizieren, falsche CRS auflisten |
| `snippets/attribute_tools.py` | Geometriefelder berechnen, Suchen & Ersetzen, Feldwerte zwischen Layern kopieren |
| `example_data/sample.gpkg` | Minimales GeoPackage mit Beispieldaten zum Testen |

---

## Voraussetzungen

- **QGIS 3.x** (getestet mit QGIS 3.28 LTR und 3.34)
- Python 3.x (wird mit QGIS mitgeliefert)
- `openpyxl` für Excel-Export: Installation über **Plugins → Python-Konsole** → `pip install openpyxl`

---

## Verwendung

### Option A — Kopieren & Einfügen in die QGIS Python-Konsole

1. QGIS öffnen
2. **Plugins → Python-Konsole** aufrufen (oder `Strg+Alt+P`)
3. Gewünschte Funktion aus den Snippet-Dateien kopieren
4. In die Konsole einfügen und aufrufen

### Option B — Als Skript laden

1. Den **Skripteditor** in der Python-Konsole öffnen (Symbol: Papier + Stift)
2. Gewünschte `.py`-Datei öffnen
3. Mit **F5** oder dem Ausführen-Button starten
4. Funktionen in der Konsole darunter aufrufen

---

## Lizenz

MIT-Lizenz — kostenlos nutzbar, veränderbar und weiterzugeben.
