"""
Attribute Tools Snippets for PyQGIS
=====================================
Nützliche Funktionen zur Arbeit mit Attributtabellen in QGIS.
Alle Snippets funktionieren eigenständig in der QGIS Python-Konsole.
"""

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsField,
    QgsFeature,
    QgsExpression,
    QgsExpressionContext,
    QgsExpressionContextUtils,
)
from PyQt5.QtCore import QVariant


# ---------------------------------------------------------------------------
# 1. Feld aus Geometrie berechnen (Länge / Fläche)
# ---------------------------------------------------------------------------

def calculate_geometry_field(
    layer_name: str,
    field_name: str = "calc_value",
    geometry_type: str = "length",
) -> bool:
    """
    Berechnet ein neues Attributfeld aus der Geometrie eines Layers.
    Unterstützt: Länge (für Linien) und Fläche (für Polygone).

    Args:
        layer_name (str): Name des Layers im Projekt.
        field_name (str): Name des neuen Feldes. Standard: "calc_value".
        geometry_type (str): "length" für Linien, "area" für Polygone.

    Returns:
        bool: True bei Erfolg, False bei Fehler.

    Beispiel:
        >>> calculate_geometry_field("Leitungen", "laenge_m", "length")
        >>> calculate_geometry_field("Flurstuecke", "flaeche_m2", "area")
    """
    project = QgsProject.instance()
    matching = [
        l for l in project.mapLayers().values()
        if l.name() == layer_name and isinstance(l, QgsVectorLayer)
    ]

    if not matching:
        print(f"Layer '{layer_name}' nicht gefunden.")
        return False

    layer = matching[0]

    # Feldtyp und QGIS-Ausdruck festlegen
    if geometry_type == "length":
        expression_str = "$length"
    elif geometry_type == "area":
        expression_str = "$area"
    else:
        print(f"Unbekannter Geometrietyp: {geometry_type}. Bitte 'length' oder 'area' angeben.")
        return False

    # Bearbeitungsmodus aktivieren
    layer.startEditing()

    # Neues Feld hinzufügen (falls noch nicht vorhanden)
    if field_name not in [f.name() for f in layer.fields()]:
        layer.addAttribute(QgsField(field_name, QVariant.Double, "double", 20, 6))
        layer.updateFields()
        print(f"  Neues Feld erstellt: {field_name}")
    else:
        print(f"  Feld '{field_name}' bereits vorhanden, wird überschrieben.")

    # Feldindex ermitteln
    field_index = layer.fields().indexOf(field_name)

    # Ausdruck vorbereiten
    expression = QgsExpression(expression_str)
    context = QgsExpressionContext()
    context.appendScopes(QgsExpressionContextUtils.globalProjectLayerScopes(layer))

    # Werte für alle Features berechnen
    updated_count = 0
    for feature in layer.getFeatures():
        context.setFeature(feature)
        value = expression.evaluate(context)

        if expression.hasEvalError():
            print(f"  Fehler bei Feature {feature.id()}: {expression.evalErrorString()}")
            continue

        layer.changeAttributeValue(feature.id(), field_index, value)
        updated_count += 1

    # Änderungen speichern
    layer.commitChanges()
    print(f"✓ {updated_count} Features aktualisiert → Feld: {field_name}")
    return True


# Beispiel-Aufruf:
# calculate_geometry_field("Leitungen", "laenge_m", "length")
# calculate_geometry_field("Flurstuecke", "flaeche_qm", "area")


# ---------------------------------------------------------------------------
# 2. Massen-Suchen und Ersetzen in einem Attributfeld
# ---------------------------------------------------------------------------

def bulk_find_replace(
    layer_name: str,
    field_name: str,
    search_value: str,
    replace_value: str,
    case_sensitive: bool = False,
) -> int:
    """
    Führt eine Massen-Suchen-und-Ersetzen-Operation auf einem Attributfeld durch.

    Args:
        layer_name (str): Name des Layers.
        field_name (str): Name des Feldes, in dem gesucht wird.
        search_value (str): Zu suchender Text.
        replace_value (str): Ersetzungstext.
        case_sensitive (bool): Groß-/Kleinschreibung beachten. Standard: False.

    Returns:
        int: Anzahl der geänderten Features.

    Beispiel:
        >>> count = bulk_find_replace("Strassen", "strassentyp", "Hauptstr.", "Hauptstraße")
        >>> print(f"{count} Werte ersetzt.")
    """
    project = QgsProject.instance()
    matching = [
        l for l in project.mapLayers().values()
        if l.name() == layer_name and isinstance(l, QgsVectorLayer)
    ]

    if not matching:
        print(f"Layer '{layer_name}' nicht gefunden.")
        return 0

    layer = matching[0]

    # Feldindex prüfen
    field_index = layer.fields().indexOf(field_name)
    if field_index == -1:
        print(f"Feld '{field_name}' nicht in Layer '{layer_name}' gefunden.")
        return 0

    # Bearbeitungsmodus aktivieren
    layer.startEditing()
    changed_count = 0

    for feature in layer.getFeatures():
        value = feature[field_name]

        # Nur String-Felder verarbeiten
        if not isinstance(value, str):
            continue

        # Suchen und Ersetzen (mit oder ohne Groß-/Kleinschreibung)
        if case_sensitive:
            new_value = value.replace(search_value, replace_value)
        else:
            # Groß-/Kleinschreibung ignorieren
            import re
            new_value = re.sub(
                re.escape(search_value),
                replace_value,
                value,
                flags=re.IGNORECASE,
            )

        # Nur ändern, wenn tatsächlich eine Änderung vorliegt
        if new_value != value:
            layer.changeAttributeValue(feature.id(), field_index, new_value)
            changed_count += 1

    # Änderungen speichern
    layer.commitChanges()
    print(f"✓ {changed_count} Werte ersetzt: '{search_value}' → '{replace_value}'")
    return changed_count


# Beispiel-Aufruf:
# count = bulk_find_replace("Adressen", "gemeinde", "Mstr.", "Musterstadt")


# ---------------------------------------------------------------------------
# 3. Feldwerte zwischen zwei Layern kopieren (über gemeinsamen Schlüssel)
# ---------------------------------------------------------------------------

def copy_field_values_between_layers(
    source_layer_name: str,
    target_layer_name: str,
    source_field: str,
    target_field: str,
    join_field: str,
) -> int:
    """
    Kopiert Feldwerte von einem Quell-Layer in einen Ziel-Layer.
    Die Zuordnung erfolgt über ein gemeinsames Schlüsselfeld (join_field).

    Args:
        source_layer_name (str): Name des Quell-Layers (Daten-Quelle).
        target_layer_name (str): Name des Ziel-Layers (wird bearbeitet).
        source_field (str): Feldname im Quell-Layer.
        target_field (str): Feldname im Ziel-Layer (muss bereits existieren).
        join_field (str): Gemeinsames Schlüsselfeld in beiden Layern.

    Returns:
        int: Anzahl der aktualisierten Features.

    Beispiel:
        >>> count = copy_field_values_between_layers(
        ...     "Leitungen_neu",
        ...     "Leitungen_alt",
        ...     "material",
        ...     "werkstoff",
        ...     "objekt_id",
        ... )
        >>> print(f"{count} Werte übertragen.")
    """
    project = QgsProject.instance()

    # Quell-Layer finden
    source_layers = [
        l for l in project.mapLayers().values()
        if l.name() == source_layer_name and isinstance(l, QgsVectorLayer)
    ]
    # Ziel-Layer finden
    target_layers = [
        l for l in project.mapLayers().values()
        if l.name() == target_layer_name and isinstance(l, QgsVectorLayer)
    ]

    if not source_layers:
        print(f"Quell-Layer '{source_layer_name}' nicht gefunden.")
        return 0
    if not target_layers:
        print(f"Ziel-Layer '{target_layer_name}' nicht gefunden.")
        return 0

    source_layer = source_layers[0]
    target_layer = target_layers[0]

    # Quell-Werte in Dictionary laden (Schlüssel → Wert)
    source_data = {}
    for feature in source_layer.getFeatures():
        key = feature[join_field]
        if key is not None:
            source_data[key] = feature[source_field]

    print(f"  {len(source_data)} Quellwerte geladen.")

    # Ziel-Feldindex ermitteln
    target_field_index = target_layer.fields().indexOf(target_field)
    if target_field_index == -1:
        print(f"Zielfeld '{target_field}' nicht im Layer '{target_layer_name}' gefunden.")
        return 0

    # Ziel-Layer bearbeiten
    target_layer.startEditing()
    updated_count = 0
    not_found_count = 0

    for feature in target_layer.getFeatures():
        key = feature[join_field]

        if key in source_data:
            value = source_data[key]
            target_layer.changeAttributeValue(feature.id(), target_field_index, value)
            updated_count += 1
        else:
            not_found_count += 1

    # Änderungen speichern
    target_layer.commitChanges()

    print(f"✓ {updated_count} Werte übertragen.")
    if not_found_count > 0:
        print(f"  ⚠ {not_found_count} Features ohne passenden Schlüssel übersprungen.")

    return updated_count


# Beispiel-Aufruf:
# copy_field_values_between_layers(
#     "Grundstuecke_2024",  # Quelle
#     "Grundstuecke_2023",  # Ziel
#     "eigentuemer",        # Quellfeld
#     "eigentuemer",        # Zielfeld
#     "flurstück_id",       # Schlüsselfeld
# )
