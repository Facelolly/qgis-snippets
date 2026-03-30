"""
Export Tools Snippets for PyQGIS
==================================
Nützliche Funktionen zum Exportieren von Layern und Attributtabellen.
Alle Snippets funktionieren eigenständig in der QGIS Python-Konsole.
"""

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsVectorFileWriter,
    QgsCoordinateTransformContext,
)


# ---------------------------------------------------------------------------
# 1. Alle Layer in eine GeoPackage-Datei exportieren
# ---------------------------------------------------------------------------

def export_all_layers_to_gpkg(output_path: str) -> None:
    """
    Exportiert alle Vektorlayer des aktuellen Projekts in eine einzige GeoPackage-Datei.
    Jeder Layer wird als eigene Tabelle gespeichert.

    Args:
        output_path (str): Zieldateipfad für die .gpkg-Datei.

    Beispiel:
        >>> export_all_layers_to_gpkg("C:/Export/projekt_export.gpkg")
    """
    project = QgsProject.instance()
    layers = [
        l for l in project.mapLayers().values()
        if isinstance(l, QgsVectorLayer)
    ]

    if not layers:
        print("Keine Vektorlayer im Projekt gefunden.")
        return

    for i, layer in enumerate(layers):
        # Optionen für den Export konfigurieren
        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "GPKG"
        options.layerName = layer.name().replace(" ", "_")

        # Ersten Layer neu erstellen, weitere anhängen
        options.actionOnExistingFile = (
            QgsVectorFileWriter.CreateOrOverwriteFile
            if i == 0
            else QgsVectorFileWriter.CreateOrOverwriteLayer
        )

        # Export durchführen
        error, msg, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer,
            output_path,
            QgsCoordinateTransformContext(),
            options,
        )

        if error == QgsVectorFileWriter.NoError:
            print(f"✓ Exportiert: {layer.name()}")
        else:
            print(f"✗ Fehler bei {layer.name()}: {msg}")

    print(f"\nExport abgeschlossen: {output_path}")


# Beispiel-Aufruf:
# export_all_layers_to_gpkg("C:/Export/alle_layer.gpkg")


# ---------------------------------------------------------------------------
# 2. Batch-Export aller Layer als Shapefile
# ---------------------------------------------------------------------------

def batch_export_to_shp(output_dir: str, epsg_code: int = None) -> None:
    """
    Exportiert alle Vektorlayer des Projekts als separate Shapefiles in ein Verzeichnis.
    Optional kann eine Zielprojektion angegeben werden.

    Args:
        output_dir (str): Zielverzeichnis für die Shapefiles.
        epsg_code (int, optional): EPSG-Code für die Reprojektion. None = Original-CRS behalten.

    Beispiel:
        >>> batch_export_to_shp("C:/Export/shapefiles/", epsg_code=25832)
    """
    import os
    from qgis.core import QgsCoordinateReferenceSystem

    # Zielverzeichnis erstellen, falls nicht vorhanden
    os.makedirs(output_dir, exist_ok=True)

    project = QgsProject.instance()
    layers = [
        l for l in project.mapLayers().values()
        if isinstance(l, QgsVectorLayer)
    ]

    # Ziel-CRS vorbereiten (falls angegeben)
    target_crs = None
    if epsg_code:
        target_crs = QgsCoordinateReferenceSystem(f"EPSG:{epsg_code}")

    for layer in layers:
        # Dateiname bereinigen (keine Sonderzeichen)
        safe_name = "".join(
            c if c.isalnum() or c in "-_" else "_"
            for c in layer.name()
        )
        output_path = os.path.join(output_dir, f"{safe_name}.shp")

        options = QgsVectorFileWriter.SaveVectorOptions()
        options.driverName = "ESRI Shapefile"
        options.fileEncoding = "UTF-8"

        # Ziel-CRS setzen (falls angegeben)
        if target_crs:
            options.ct = QgsCoordinateTransformContext()

        error, msg, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
            layer,
            output_path,
            QgsCoordinateTransformContext(),
            options,
        )

        if error == QgsVectorFileWriter.NoError:
            print(f"✓ {layer.name()} → {output_path}")
        else:
            print(f"✗ Fehler bei {layer.name()}: {msg}")

    print(f"\nBatch-Export abgeschlossen: {output_dir}")


# Beispiel-Aufruf:
# batch_export_to_shp("C:/Export/shapefiles/", epsg_code=25832)


# ---------------------------------------------------------------------------
# 3. Attributtabelle eines Layers in Excel exportieren
# ---------------------------------------------------------------------------

def export_attribute_table_to_excel(layer_name: str, output_path: str) -> None:
    """
    Exportiert die Attributtabelle eines QGIS-Layers als Excel-Datei (.xlsx).
    Erfordert: openpyxl (pip install openpyxl)

    Args:
        layer_name (str): Name des Layers im aktuellen QGIS-Projekt.
        output_path (str): Zieldateipfad für die .xlsx-Datei.

    Beispiel:
        >>> export_attribute_table_to_excel("Grundstuecke", "C:/Export/tabelle.xlsx")
    """
    try:
        import openpyxl
    except ImportError:
        print("openpyxl nicht installiert. Bitte ausführen: pip install openpyxl")
        return

    # Layer aus dem Projekt holen
    project = QgsProject.instance()
    matching = [
        l for l in project.mapLayers().values()
        if l.name() == layer_name and isinstance(l, QgsVectorLayer)
    ]

    if not matching:
        print(f"Layer '{layer_name}' nicht gefunden.")
        return

    layer = matching[0]

    # Neue Arbeitsmappe erstellen
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = layer_name[:31]  # Excel-Limit: 31 Zeichen

    # Feldnamen als Kopfzeile schreiben
    field_names = [field.name() for field in layer.fields()]
    ws.append(field_names)

    # Kopfzeile formatieren (fett)
    from openpyxl.styles import Font
    for cell in ws[1]:
        cell.font = Font(bold=True)

    # Features (Zeilen) schreiben
    for feature in layer.getFeatures():
        row = []
        for field_name in field_names:
            value = feature[field_name]
            # NULL-Werte als leere Strings behandeln
            row.append("" if value is None else value)
        ws.append(row)

    # Spaltenbreiten automatisch anpassen
    for col in ws.columns:
        max_len = max((len(str(cell.value or "")) for cell in col), default=0)
        ws.column_dimensions[col[0].column_letter].width = min(max_len + 2, 50)

    # Datei speichern
    wb.save(output_path)
    feat_count = layer.featureCount()
    print(f"✓ {feat_count} Zeilen exportiert → {output_path}")


# Beispiel-Aufruf:
# export_attribute_table_to_excel("Leitungen", "C:/Export/leitungen_tabelle.xlsx")
