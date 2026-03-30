import sqlite3, struct, os

OUTPUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample.gpkg")

if os.path.exists(OUTPUT):
    os.remove(OUTPUT)

def wkb_point(x, y):
    return struct.pack("<BIdd", 1, 1, x, y)

def wkb_line(pts):
    d = struct.pack("<BII", 1, 2, len(pts))
    for x, y in pts: d += struct.pack("<dd", x, y)
    return d

def wkb_poly(ring):
    d = struct.pack("<BIII", 1, 3, 1, len(ring))
    for x, y in ring: d += struct.pack("<dd", x, y)
    return d

def gpkg(wkb, srs=25832):
    return b"GP" + bytes([0, 1]) + struct.pack("<i", srs) + wkb

conn = sqlite3.connect(OUTPUT)
c = conn.cursor()

c.executescript("""
CREATE TABLE gpkg_spatial_ref_sys (
    srs_name TEXT NOT NULL, srs_id INTEGER NOT NULL PRIMARY KEY,
    organization TEXT NOT NULL, organization_coordsys_id INTEGER NOT NULL,
    definition TEXT NOT NULL, description TEXT);
CREATE TABLE gpkg_contents (
    table_name TEXT NOT NULL PRIMARY KEY, data_type TEXT NOT NULL,
    identifier TEXT, description TEXT DEFAULT '',
    last_change DATETIME NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
    min_x REAL, min_y REAL, max_x REAL, max_y REAL, srs_id INTEGER);
CREATE TABLE gpkg_geometry_columns (
    table_name TEXT NOT NULL, column_name TEXT NOT NULL,
    geometry_type_name TEXT NOT NULL, srs_id INTEGER NOT NULL,
    z TINYINT NOT NULL, m TINYINT NOT NULL,
    CONSTRAINT pk PRIMARY KEY (table_name, column_name));
""")

c.executemany("INSERT INTO gpkg_spatial_ref_sys VALUES (?,?,?,?,?,?)", [
    ("Undefined Cartesian SRS", -1, "NONE", -1, "undefined", None),
    ("Undefined Geographic SRS", 0, "NONE", 0, "undefined", None),
    ("WGS 84", 4326, "EPSG", 4326, "GEOGCRS[\"WGS 84\"]", "WGS 84"),
    ("ETRS89 / UTM zone 32N", 25832, "EPSG", 25832,
     "PROJCRS[\"ETRS89 / UTM zone 32N\",BASEGEOGCRS[\"ETRS89\"],"
     "CONVERSION[\"UTM zone 32N\",METHOD[\"Transverse Mercator\"],"
     "PARAMETER[\"Longitude of natural origin\",9],"
     "PARAMETER[\"Scale factor at natural origin\",0.9996],"
     "PARAMETER[\"False easting\",500000],"
     "PARAMETER[\"False northing\",0]]]", "ETRS89 UTM32N"),
])

# --- Messpunkte (Punkte) ---
c.execute("CREATE TABLE Messpunkte (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, name TEXT, typ TEXT, messwert REAL)")
for name, typ, wert, x, y in [
    ("MP-001", "Grundwasser", 12.5, 390000.0, 5820000.0),
    ("MP-002", "Grundwasser", 11.8, 391500.0, 5821000.0),
    ("MP-003", "Boden",        8.3, 390800.0, 5819500.0),
    ("MP-004", "Boden",        9.1, 392000.0, 5820500.0),
    ("MP-005", "Luft",        0.02, 391000.0, 5822000.0),
]:
    c.execute("INSERT INTO Messpunkte (geom,name,typ,messwert) VALUES (?,?,?,?)",
              (gpkg(wkb_point(x, y)), name, typ, wert))
c.execute("INSERT INTO gpkg_contents VALUES ('Messpunkte','features','Messpunkte','Beispiel-Messpunkte',"
          "strftime('%Y-%m-%dT%H:%M:%fZ','now'),390000,5819500,392000,5822000,25832)")
c.execute("INSERT INTO gpkg_geometry_columns VALUES ('Messpunkte','geom','POINT',25832,0,0)")

# --- Leitungen (Linien) ---
c.execute("CREATE TABLE Leitungen (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, bezeichnung TEXT, material TEXT, durchmesser INTEGER, baujahr INTEGER)")
for bez, mat, dm, bj, pts in [
    ("L-001", "PVC",   100, 1985, [(390100,5820100),(390500,5820100),(390500,5820400)]),
    ("L-002", "GGG",   150, 1972, [(390500,5820400),(391000,5820400),(391000,5820800)]),
    ("L-003", "HDPE",   80, 2015, [(391000,5820800),(391500,5820800)]),
    ("L-004", "Stahl", 200, 1965, [(390200,5821000),(390700,5821000),(391200,5821000)]),
]:
    c.execute("INSERT INTO Leitungen (geom,bezeichnung,material,durchmesser,baujahr) VALUES (?,?,?,?,?)",
              (gpkg(wkb_line(pts)), bez, mat, dm, bj))
c.execute("INSERT INTO gpkg_contents VALUES ('Leitungen','features','Leitungen','Beispiel-Leitungsnetz',"
          "strftime('%Y-%m-%dT%H:%M:%fZ','now'),390100,5820100,391500,5821000,25832)")
c.execute("INSERT INTO gpkg_geometry_columns VALUES ('Leitungen','geom','LINESTRING',25832,0,0)")

# --- Grundstuecke (Polygone) ---
c.execute("CREATE TABLE Grundstuecke (fid INTEGER PRIMARY KEY AUTOINCREMENT, geom BLOB, flurnummer TEXT, gemarkung TEXT, eigentuemer TEXT, flaeche_m2 REAL)")
for flur, gem, eigen, ring in [
    ("001/1", "Musterhausen", "Mustermann, Max",   [(390000,5820000),(390400,5820000),(390400,5820300),(390000,5820300),(390000,5820000)]),
    ("001/2", "Musterhausen", "Musterfrau, Maria", [(390400,5820000),(390800,5820000),(390800,5820200),(390400,5820200),(390400,5820000)]),
    ("002/1", "Musterhausen", "Schmidt, Karl",     [(390000,5820300),(390600,5820300),(390600,5820600),(390000,5820600),(390000,5820300)]),
]:
    n = len(ring) - 1
    area = abs(sum(ring[i][0]*ring[i+1][1] - ring[i+1][0]*ring[i][1] for i in range(n))) / 2
    c.execute("INSERT INTO Grundstuecke (geom,flurnummer,gemarkung,eigentuemer,flaeche_m2) VALUES (?,?,?,?,?)",
              (gpkg(wkb_poly(ring)), flur, gem, eigen, area))
c.execute("INSERT INTO gpkg_contents VALUES ('Grundstuecke','features','Grundstuecke','Beispiel-Grundstuecke',"
          "strftime('%Y-%m-%dT%H:%M:%fZ','now'),390000,5820000,390800,5820600,25832)")
c.execute("INSERT INTO gpkg_geometry_columns VALUES ('Grundstuecke','geom','POLYGON',25832,0,0)")

conn.commit()
conn.close()

size_kb = os.path.getsize(OUTPUT) / 1024
print(f"sample.gpkg: {OUTPUT}")
print(f"Size: {size_kb:.1f} KB")
print("Layers: Messpunkte (5 pts), Leitungen (4 lines), Grundstuecke (3 polys), CRS: EPSG:25832")
