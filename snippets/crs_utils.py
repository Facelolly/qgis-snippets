"""
CRS Utility Snippets for PyQGIS
=================================
Nützliche Funktionen zur Verwaltung von Koordinatenreferenzsystemen (CRS/KBS).
Alle Snippets funktionieren eigenständig in der QGIS Python-Konsole.
"""

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsCoordinateReferenceSystem,
    QgsCoordinateTransform,
    QgsVectorFileWriter,
    QgsCoordinateTransformContext,
)


# ---------------------------------------------------------------------------
# 1. CRS aller Layer im Projekt prüfen und anzeigen
# ---------------------------------------------------------------------------

def check_crs_of_all_layers() -> dict:
    """
    Gibt eine Übersicht aller Layer im Projekt mit ihrem jeweiligen CRS aus.

    Returns:
        dict: Dictionary mit Layername → EPSG-Code (oder 'Unbekannt').

    Beispiel:
        >>> crs_info = check_crs_of_all_layers()
        >>> for name, epsg in crs_info.items():
        ...     print(f"{name}: {epsg}")
    """
    project = QgsProject.instance()
    crs_info = {}

    print(f"{'Layername':<40} {'EPSG':>10} {'CRS-Beschreibung'}")
    print("-" * 75)

    for layer in project.mapLayers().values():
        crs = layer.crs()
        # EPSG-Code extrahieren (falls vorhanden)
        auth_id = crs.authid()  # z.B. "EPSG:25832"
        description = crs.description()

        crs_info[layer.name()] = auth_id
        print(f"{layer.name():<40} {auth_id:>10}  {description}")

    return crs_info


# Beispiel-Aufruf:
# check_crs_of_all_layers()


# ---------------------------------------------------------------------------
# 2. Layer auf EPSG:25832 (UTM Zone 32N) reprojizieren
# ---------------------------------------------------------------------------

def reproject_layer_to_epsg25832(
    layer_name: str,
    output_path: str,
    target_epsg: int = 25832,
) -> QgsVectorLayer | None:
    """
    Reprojiziiert einen Layer in das ETRS89 / UTM Zone 32N (EPSG:25832) System
    und speichert ihn als neue Datei. Der neue Layer wird dem Projekt hinzugefügt.

    Args:
        layer_name (str): Name des Quell-Layers im Projekt.
        output_path (str): Ausgabepfad für den reprojizierten Layer (.gpkg oder .shp).
        target_epsg (int): Ziel-EPSG-Code. Standard: 25832.

    Returns:
        QgsVectorLayer | None: Der neue reprojizierte Layer, oder None bei Fehler.

    Beispiel:
        >>> new_layer = reproject_layer_to_epsg25832(
        ...     "Flurstuecke",
        ...     "C:/Export/flurstuecke_utm32.gpkg"
        ... )
    """
    project = QgsProject.instance()

    # Quell-Layer suchen
    source_layers = [
        l for l in project.mapLayers().values()
        if l.name() == layer_name and isinstance(l, QgsVectorLayer)
    ]

    if not source_layers:
        print(f"Layer '{layer_name}' nicht gefunden.")
        return None

    source_layer = source_layers[0]

    # Ziel-CRS definieren
    target_crs = QgsCoordinateReferenceSystem(f"EPSG:{target_epsg}")
    if not target_crs.isValid():
        print(f"Ungültiger EPSG-Code: {target_epsg}")
        return None

    print(f"Reprojiziere: {source_layer.crs().authid()} → EPSG:{target_epsg}")

    # Export-Optionen mit CRS-Transformation
    options = QgsVectorFileWriter.SaveVectorOptions()
    options.driverName = "GPKG" if output_path.endswith(".gpkg") else "ESRI Shapefile"
    options.fileEncoding = "UTF-8"

    # Koordinatentransformation einrichten
    transform = QgsCoordinateTransform(
        source_layer.crs(),
        target_crs,
        project,
    )
    options.ct = transform

    error, msg, _, _ = QgsVectorFileWriter.writeAsVectorFormatV3(
        source_layer,
        output_path,
        QgsCoordinateTransformContext(),
        options,
    )

    if error != QgsVectorFileWriter.NoError:
        print(f"✗ Fehler beim Exportieren: {msg}")
        return None

    # Neuen Layer laden und dem Projekt hinzufügen
    new_layer = QgsVectorLayer(output_path, f"{layer_name}_UTM32", "ogr")
    if new_layer.isValid():
        QgsProject.instance().addMapLayer(new_layer)
        print(f"✓ Reprojiziert und geladen: {new_layer.name()}")
        return new_layer
    else:
        print("✗ Neuer Layer konnte nicht geladen werden.")
        return None


# Beispiel-Aufruf:
# new_layer = reproject_layer_to_epsg25832("Leitungen", "C:/Export/leitungen_utm32.gpkg")


# ---------------------------------------------------------------------------
# 3. Layer mit falschem CRS auflisten
# ---------------------------------------------------------------------------

def list_layers_with_wrong_crs(expected_epsg: int = 25832) -> list:
    """
    Listet alle Layer auf, deren CRS nicht dem erwarteten EPSG-Code entspricht.

    Args:
        expected_epsg (int): Erwarteter EPSG-Code. Standard: 25832 (ETRS89/UTM32N).

    Returns:
        list: Liste der Layernamen mit abweichendem CRS.

    Beispiel:
        >>> wrong = list_layers_with_wrong_crs(25832)
        >>> print(f"{len(wrong)} Layer mit abweichendem CRS gefunden.")
    """
    project = QgsProject.instance()
    expected_auth_id = f"EPSG:{expected_epsg}"
    wrong_crs_layers = []

    print(f"Suche Layer mit abweichendem CRS (Erwartet: {expected_auth_id})")
    print("-" * 60)

    for layer in project.mapLayers().values():
        actual_auth_id = layer.crs().authid()

        if actual_auth_id != expected_auth_id:
            wrong_crs_layers.append(layer.name())
            print(
                f"  ✗ {layer.name():<35} → {actual_auth_id} "
                f"(erwartet: {expected_auth_id})"
            )

    if not wrong_crs_layers:
        print(f"  ✓ Alle Layer haben das korrekte CRS ({expected_auth_id}).")
    else:
        print(f"\n{len(wrong_crs_layers)} Layer mit abweichendem CRS gefunden.")

    return wrong_crs_layers


# Beispiel-Aufruf:
# falsche_layer = list_layers_with_wrong_crs(25832)
