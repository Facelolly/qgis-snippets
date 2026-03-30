"""
Erstellt eine minimale GeoPackage-Beispieldatei (sample.gpkg) für die qgis-snippets.
Dieses Skript kann außerhalb von QGIS mit Standard-Python ausgeführt werden.

Ausführen: python create_sample_gpkg.py
"""

import sqlite3
import struct
import os

OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "sample.gpkg")


def create_wkb_point(x: float, y: float) -> bytes:
    """Erstellt ein WKB-Point-Byte-Array (Well-Known Binary)."""
    # WKB: ByteOrder(1) + WKBType(4) + X(8) + Y(8) = 21 bytes
    return struct.pack("<BIdd", 1, 1, x, y)


def create_wkb_linestring(points: list) -> bytes:
    """Erstellt ein WKB-LineString-Byte-Array."""
    n = len(points)
    data = struct.pack("<BII", 1, 2, n)
    for x, y in points:
        data += struct.pack("<dd", x, y)
    return data


def create_wkb_polygon(ring: list) -> bytes:
    """Erstellt ein WKB-Polygon-Byte-Array (einfacher Ring)."""
    n = len(ring)
    data = struct.pack("<BIII", 1, 3, 1, n)  # 1 ring
    for x, y in ring:
        data += struct.pack("<dd", x, y)
    return data


def create_gpkg_header(wkb: bytes, srs_id: int = 25832) -> bytes:
    """Erstellt einen GeoPackage-Geometrie-Header (GPKG-Standard)."""
    # Magic: 0x4750 ('GP'), Version: 0, Flags: 0x01 (little-endian, has envelope)
    magic = b'GP'
    version = struct.pack("B", 0)
    flags = struct.pack("B", 0x01)
    srs = struct.pack("<i", srs_id)
    # Kein Envelope (flags = 0x01 = kein Envelope-Typ)
    return magic + version + flags + srs + wkb


def build_sample_gpkg(path: str) -> None:
    """Erstellt das minimale GeoPackage mit 3 Beispiel-Layern."""

    conn = sqlite3.connect(path)
    c = conn.cursor()

    # --- GeoPackage Pflicht-Tabellen erstellen ---

    # gpkg_spatial_ref_sys (Koordinatensysteme)
    c.execute("""
        CREATE TABLE IF NOT EXISTS gpkg_spatial_ref_sys (
            srs_name TEXT NOT NULL,
            srs_id INTEGER NOT NULL PRIMARY KEY,
            organization TEXT NOT NULL,
            organization_coordsys_id INTEGER NOT NULL,
            definition TEXT NOT NULL,
            description TEXT
        )
    """)

    # Standard-CRS eintragen
    c.executemany(
        "INSERT OR IGNORE INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)",
        [
            ("Undefined Cartesian SRS", -1, "NONE", -1, "undefined", None),
            ("Undefined Geographic SRS", 0, "NONE", 0, "undefined", None),
            ("WGS 84 Geographic 2D", 4326, "EPSG", 4326,
             'GEOGCRS["WGS 84",DATUM["World Geodetic System 1984",'
             'ELLIPSOID["WGS 84",6378137,298.257223563]],'
             'CS[ellipsoidal,2],AXIS["geodetic latitude",north],'
             'AXIS["geodetic longitude",east],UNIT["degree",0.0174532925199433]]',
             "WGS 84"),
            ("ETRS89 / UTM zone 32N", 25832, "EPSG", 25832,
             'PROJCRS["ETRS89 / UTM zone 32N",'
             'BASEGEOGCRS["ETRS89",DATUM["European Terrestrial Reference System 1989",'
             'ELLIPSOID["GRS 1980",6378137,298.257222101]]],'
             'CONVERSION["UTM zone 32N",METHOD["Transverse Mercator"],'
             'PARAMETER["Latitude of natural origin",0],'
             'PARAMETER["Longitude of natural origin",9],'
             'PARAMETER["Scale factor at natural origin",0.9996],'
             'PARAMETER["False easting",500000],'
             'PARAMETER["False northing",0]],'
             'CS[Cartesian,2],AXIS["easting",east],AXIS["northing",north],'
             'UNIT["metre",1]]',
             "ETRS89 / UTM zone 32N"),
        ],
    )

    # gpkg_contents (Layer-Metadaten)
    c.execute("""
        CREATE TABLE IF NOT EXISTS gpkg_contents (
            table_name TEXT NOT NULL PRIMARY KEY,
            data_type TEXT NOT NULL,
            identifier TEXT,
            description TEXT DEFAULT '',
            last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
            min_x REAL,
            min_y REAL,
            max_x REAL,
            max_y REAL,
            srs_id INTEGER,
            CONSTRAINT fk_gc_r_srs_id FOREIGN KEY (srs_id) REFERENCES gpkg_spatial_ref_sys(srs_id)
        )
    """)

    # gpkg_geometry_columns
    c.execute("""
        CREATE TABLE IF NOT EXISTS gpkg_geometry_columns (
            table_name TEXT NOT NULL,
            column_name TEXT NOT NULL,
            geometry_type_name TEXT NOT NULL,
            srs_id INTEGER NOT NULL,
            z TINYINT NOT NULL,
            m TINYINT NOT NULL,
            CONSTRAINT pk_geom_cols PRIMARY KEY (table_name, column_name)
        )
    """)

    # --- Layer 1: Punkte (Messpunkte) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Messpunkte (
            fid INTEGER PRIMARY KEY AUTOINCREMENT,
            geom BLOB,
            name TEXT,
            typ TEXT,
            messwert REAL
        )
    """)

    # Beispiel-Punkte im ETRS89/UTM32N (Region Deutschland)
    punkte = [
        ("MP-001", "Grundwasser", 12.5,   390000.0, 5820000.0),
        ("MP-002", "Grundwasser", 11.8,   391500.0, 5821000.0),
        ("MP-003", "Boden",       8.3,    390800.0, 5819500.0),
        ("MP-004", "Boden",       9.1,    392000.0, 5820500.0),
        ("MP-005", "Luft",        0.02,   391000.0, 5822000.0),
    ]

    for name, typ, wert, x, y in punkte:
        geom = create_gpkg_header(create_wkb_point(x, y), 25832)
        c.execute(
            "INSERT INTO Messpunkte (geom, name, typ, messwert) VALUES (?,?,?,?)",
            (geom, name, typ, wert),
        )

    c.execute("""
        INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, max_y, srs_id)
        VALUES ('Messpunkte','features','Messpunkte','Beispiel-Messpunkte',390000,5819500,392000,5822000,25832)
    """)
    c.execute("""
        INSERT INTO gpkg_geometry_columns VALUES ('Messpunkte','geom','POINT',25832,0,0)
    """)

    # --- Layer 2: Linien (Leitungen) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Leitungen (
            fid INTEGER PRIMARY KEY AUTOINCREMENT,
            geom BLOB,
            bezeichnung TEXT,
            material TEXT,
            durchmesser INTEGER,
            baujahr INTEGER
        )
    """)

    leitungen = [
        ("L-001", "PVC",   100, 1985, [(390100, 5820100), (390500, 5820100), (390500, 5820400)]),
        ("L-002", "GGG",   150, 1972, [(390500, 5820400), (391000, 5820400), (391000, 5820800)]),
        ("L-003", "HDPE",  80,  2015, [(391000, 5820800), (391500, 5820800)]),
        ("L-004", "Stahl", 200, 1965, [(390200, 5821000), (390700, 5821000), (391200, 5821000)]),
    ]

    for bez, mat, dm, bj, pts in leitungen:
        geom = create_gpkg_header(create_wkb_linestring(pts), 25832)
        c.execute(
            "INSERT INTO Leitungen (geom, bezeichnung, material, durchmesser, baujahr) VALUES (?,?,?,?,?)",
            (geom, bez, mat, dm, bj),
        )

    xs = [p[0] for _, _, _, _, pts in leitungen for p in pts]
    ys = [p[1] for _, _, _, _, pts in leitungen for p in pts]
    c.execute("""
        INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, max_y, srs_id)
        VALUES ('Leitungen','features','Leitungen','Beispiel-Leitungsnetz',?,?,?,?,25832)
    """, (min(xs), min(ys), max(xs), max(ys)))
    c.execute("""
        INSERT INTO gpkg_geometry_columns VALUES ('Leitungen','geom','LINESTRING',25832,0,0)
    """)

    # --- Layer 3: Polygone (Grundstücke) ---
    c.execute("""
        CREATE TABLE IF NOT EXISTS Grundstuecke (
            fid INTEGER PRIMARY KEY AUTOINCREMENT,
            geom BLOB,
            flurnummer TEXT,
            gemarkung TEXT,
            eigentuemer TEXT,
            flaeche_m2 REAL
        )
    """)

    grundstuecke = [
        ("001/1", "Musterhausen", "Mustermann, Max",
         [(390000, 5820000), (390400, 5820000), (390400, 5820300), (390000, 5820300), (390000, 5820000)]),
        ("001/2", "Musterhausen", "Musterfrau, Maria",
         [(390400, 5820000), (390800, 5820000), (390800, 5820200), (390400, 5820200), (390400, 5820000)]),
        ("002/1", "Musterhausen", "Schmidt, Karl",
         [(390000, 5820300), (390600, 5820300), (390600, 5820600), (390000, 5820600), (390000, 5820300)]),
    ]

    def poly_area(pts):
        """Flächenberechnung mit Gauss'scher Formel."""
        n = len(pts) - 1
        area = 0
        for i in range(n):
            area += pts[i][0] * pts[i+1][1]
            area -= pts[i+1][0] * pts[i][1]
        return abs(area) / 2

    for flur, gem, eigen, ring in grundstuecke:
        area = poly_area(ring)
        geom = create_gpkg_header(create_wkb_polygon(ring), 25832)
        c.execute(
            "INSERT INTO Grundstuecke (geom, flurnummer, gemarkung, eigentuemer, flaeche_m2) VALUES (?,?,?,?,?)",
            (geom, flur, gem, eigen, area),
        )

    c.execute("""
        INSERT INTO gpkg_contents (table_name, data_type, identifier, description, min_x, min_y, max_x, max_y, srs_id)
        VALUES ('Grundstuecke','features','Grundstuecke','Beispiel-Grundstuecke',390000,5820000,390800,5820600,25832)
    """)
    c.execute("""
        INSERT INTO gpkg_geometry_columns VALUES ('Grundstuecke','geom','POLYGON',25832,0,0)
    """)

    conn.commit()
    conn.close()

    size_kb = os.path.getsize(path) / 1024
    print(f"✓ sample.gpkg erstellt: {path}")
    print(f"  Größe: {size_kb:.1f} KB")
    print(f"  Layer: Messpunkte (5 Punkte), Leitungen (4 Linien), Grundstuecke (3 Polygone)")
    print(f"  CRS: EPSG:25832 (ETRS89 / UTM Zone 32N)")


if __name__ == "__main__":
    build_sample_gpkg(OUTPUT_PATH)
