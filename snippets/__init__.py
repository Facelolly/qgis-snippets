# PyQGIS Snippets Package
# Importiere alle Funktionen für einfachen Zugriff

from .layer_management import (
    load_all_layers_from_gpkg,
    remove_duplicate_layers,
    set_crs_for_all_layers,
    group_layers_by_prefix,
)

from .export_tools import (
    export_all_layers_to_gpkg,
    batch_export_to_shp,
    export_attribute_table_to_excel,
)

from .crs_utils import (
    check_crs_of_all_layers,
    reproject_layer_to_epsg25832,
    list_layers_with_wrong_crs,
)

from .attribute_tools import (
    calculate_geometry_field,
    bulk_find_replace,
    copy_field_values_between_layers,
)

__all__ = [
    # Layer Management
    "load_all_layers_from_gpkg",
    "remove_duplicate_layers",
    "set_crs_for_all_layers",
    "group_layers_by_prefix",
    # Export Tools
    "export_all_layers_to_gpkg",
    "batch_export_to_shp",
    "export_attribute_table_to_excel",
    # CRS Utils
    "check_crs_of_all_layers",
    "reproject_layer_to_epsg25832",
    "list_layers_with_wrong_crs",
    # Attribute Tools
    "calculate_geometry_field",
    "bulk_find_replace",
    "copy_field_values_between_layers",
]
