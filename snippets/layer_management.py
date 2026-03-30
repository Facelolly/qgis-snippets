"""
Layer Management Snippets for PyQGIS
=====================================
Nützliche Funktionen zur Layerverwaltung in QGIS.
Alle Snippets funktionieren eigenständig in der QGIS Python-Konsole.
"""

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsLayerTreeGroup,
    QgsLayerTreeLayer,
)


# ---------------------------------------------------------------------------
# 1. Alle Layer aus einer GeoPackage-Datei laden
# ---------------------------------------------------------------------------

def load_all_layers_from_gpkg(gpkg_path: str) -> list:
    """
    Lädt alle Vektorlayer aus einer GeoPackage-Datei in das aktuelle QGIS-Projekt.

    Args:
        gpkg_path (str): Dateipfad zur .gpkg-Datei.

    Returns:
        list: Liste der geladenen QgsVectorLayer-Objekte.

    Beispiel:
        >>> layers = load_all_layers_from_gpkg("/pfad/zu/datei.gpkg")
        >>> print(f"{len(layers)} Layer geladen.")
    """
    import sqlite3

    loaded = []

    # Tabellennamen aus der SQLite-Datenbank auslesen
    conn = sqlite3.connect(gpkg_path)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT table_name FROM gpkg_contents WHERE data_type='features'"
    )
    table_names = [row[0] for row in cursor.fetchall()]
    conn.close()

    for name in table_names:
        # GPKG-Layer-URI zusammensetzen
        uri = f"{gpkg_path}|layername={name}"
        layer = QgsVectorLayer(uri, name, "ogr")

        if layer.isValid():
            QgsProject.instance().addMapLayer(layer)
            loaded.append(layer)
            print(f"✓ Layer geladen: {name}")
        else:
            print(f"✗ Fehler beim Laden: {name}")

    return loaded


# Beispiel-Aufruf:
# layers = load_all_layers_from_gpkg("C:/Daten/meine_daten.gpkg")


# ---------------------------------------------------------------------------
# 2. Doppelte Layer entfernen (gleicher Name)
# ---------------------------------------------------------------------------

def remove_duplicate_layers() -> int:
    """
    Entfernt doppelt vorhandene Layer aus dem Projekt (gleicher Name).
    Behält jeweils den ersten gefundenen Layer.

    Returns:
        int: Anzahl der entfernten Layer.

    Beispiel:
        >>> count = remove_duplicate_layers()
        >>> print(f"{count} doppelte Layer entfernt.")
    """
    project = QgsProject.instance()
    seen_names = {}
    to_remove = []

    for layer in project.mapLayers().values():
        name = layer.name()
        if name in seen_names:
            to_remove.append(layer.id())
            print(f"  → Duplikat gefunden: {name} (ID: {layer.id()})")
        else:
            seen_names[name] = layer.id()

    for layer_id in to_remove:
        project.removeMapLayer(layer_id)

    print(f"{len(to_remove)} doppelte Layer entfernt.")
    return len(to_remove)


# Beispiel-Aufruf:
# remove_duplicate_layers()


# ---------------------------------------------------------------------------
# 3. CRS für alle Layer setzen
# ---------------------------------------------------------------------------

def set_crs_for_all_layers(epsg_code: int = 25832) -> None:
    """
    Setzt das Koordinatenreferenzsystem (CRS) für alle Vektorlayer im Projekt.
    ACHTUNG: Setzt nur die Projektionsdefinition, reprojiziiert NICHT die Geometrien.

    Args:
        epsg_code (int): EPSG-Code des Zielprojektionssystems. Standard: 25832 (ETRS89/UTM32N).

    Beispiel:
        >>> set_crs_for_all_layers(25832)
    """
    from qgis.core import QgsCoordinateReferenceSystem

    # Ziel-CRS erstellen
    crs = QgsCoordinateReferenceSystem(f"EPSG:{epsg_code}")

    if not crs.isValid():
        print(f"Ungültiger EPSG-Code: {epsg_code}")
        return

    project = QgsProject.instance()
    count = 0

    for layer in project.mapLayers().values():
        if isinstance(layer, QgsVectorLayer):
            layer.setCrs(crs)
            count += 1
            print(f"  CRS gesetzt: {layer.name()} → EPSG:{epsg_code}")

    print(f"CRS für {count} Layer gesetzt.")


# Beispiel-Aufruf:
# set_crs_for_all_layers(25832)


# ---------------------------------------------------------------------------
# 4. Layer nach Präfix in Gruppen einteilen
# ---------------------------------------------------------------------------

def group_layers_by_prefix(separator: str = "_") -> dict:
    """
    Gruppiert alle Layer im Layerbaum nach ihrem Namenspräfix.
    Beispiel: "Strassen_Autobahn" und "Strassen_Landstrasse" → Gruppe "Strassen".

    Args:
        separator (str): Trennzeichen zwischen Präfix und Layername. Standard: "_".

    Returns:
        dict: Dictionary mit Präfix → Liste von Layer-IDs.

    Beispiel:
        >>> groups = group_layers_by_prefix("_")
        >>> print(groups)
    """
    project = QgsProject.instance()
    root = project.layerTreeRoot()

    # Bestehende Gruppen und Layer-Präfixe sammeln
    prefix_map: dict = {}

    for layer in project.mapLayers().values():
        name = layer.name()
        if separator in name:
            prefix = name.split(separator)[0]
        else:
            prefix = "Sonstige"

        if prefix not in prefix_map:
            prefix_map[prefix] = []
        prefix_map[prefix].append(layer.id())

    # Gruppen im Layerbaum erstellen und Layer verschieben
    for prefix, layer_ids in prefix_map.items():
        if len(layer_ids) < 2:
            # Einzelne Layer nicht gruppieren
            continue

        # Neue Gruppe erstellen (falls nicht vorhanden)
        group = root.findGroup(prefix)
        if group is None:
            group = root.addGroup(prefix)
            print(f"  Gruppe erstellt: {prefix}")

        # Layer in die Gruppe verschieben
        for layer_id in layer_ids:
            layer_node = root.findLayer(layer_id)
            if layer_node:
                # Layer-Node klonen und in Gruppe einfügen
                clone = layer_node.clone()
                group.insertChildNode(0, clone)
                root.removeChildNode(layer_node)

    return prefix_map


# Beispiel-Aufruf:
# groups = group_layers_by_prefix("_")
# print(groups)
