"""Refresh data/lights.json from the U.S. Coast Guard Light List, Great Lakes (District 9).

First choice: the GeoJSON files NAVCEN publishes at https://navcen.uscg.gov/msi
Fallback:     NOAA's copy of the same list (refreshed less often).
Uses only the Python standard library. Run:  python tools/update_lights.py
"""
import datetime, email.utils, json, pathlib, re, sys, urllib.error, urllib.parse, urllib.request

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "lights.json"
NAVCEN = "https://navcen.uscg.gov/sites/default/files/msi/lightListD09_{}.geojson"
NOAA = "https://coast.noaa.gov/arcgis/rest/services/Hosted/AtoNs/FeatureServer/0"
MINIMUM = 1500  # refuse to publish a list that looks cut short


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "GLLKA-lights-map/1.0"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r), r.headers.get("Last-Modified")


def num(v):
    try:
        f = float(v)
        return int(f) if f == int(f) else round(f, 2)
    except (TypeError, ValueError):
        return None


def light(n, name, char, x, y, height, rng, structure, remark):
    name, char = (name or "").strip(), (char or "").strip()
    x, y = num_f(x), num_f(y)
    # V-AIS marks exist only on a ship's screen, so there is no light to draw
    if not (name and x and y) or "V-AIS" in name:
        return None
    # The list leaves the flash pattern blank for some real lights, so go by the name. The page says the pattern is
    # not given. Canadian ones are skipped here because Canada's own list has them.
    if not char and (not re.search(r"\bLight(ed|house)?\b", name) or re.search(r"daybeacon|power and light|\(C\)", name, re.I)
                     or ("buoy" in name.lower() and "lighted" not in name.lower())
                     or "remove from list" in (remark or "").lower()):
        return None
    o = {"n": num(n), "name": name, "c": char, "x": round(x, 5), "y": round(y, 5)}
    if num(height): o["h"] = num(height)
    if num(rng): o["r"] = num(rng)
    if "buoy" in name.lower(): o["b"] = 1
    if structure and structure.strip(): o["structure"] = structure.strip()
    if remark and remark.strip(): o["note"] = remark.strip()
    return o


def num_f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def from_navcen():
    rows, newest = [], None
    for i in range(1, 40):
        try:
            data, stamp = fetch(NAVCEN.format(i))
        except urllib.error.HTTPError as e:
            if e.code == 404 and i > 1:
                break  # past the last file
            raise
        if stamp:
            newest = max(filter(None, [newest, email.utils.parsedate_to_datetime(stamp).date().isoformat()]))
        for f in data["features"]:
            p = f["properties"]
            if str(p.get("INACTIVE") or "").upper() in ("Y", "YES", "TRUE"):
                continue
            rows.append(light(p.get("LIGHT_LIST_NUMBER"), p.get("NAME"), p.get("LIGHT_CHAR"),
                              p.get("DECIMAL_LONGITUDE"), p.get("DECIMAL_LATITUDE"), p.get("LIGHT_FOCAL_PLANE"),
                              p.get("LIGHT_NOM_RANGE"), p.get("STRUCTURE_REMARK"), p.get("REMARK")))
    return rows, newest, "U.S. Coast Guard Light List, District 9 (NAVCEN)"


def from_noaa():
    info, _ = fetch(NOAA + "?f=json")
    edited = datetime.datetime.fromtimestamp(info["editingInfo"]["lastEditDate"] / 1000, datetime.timezone.utc)
    rows, start = [], 0
    while True:
        q = urllib.parse.urlencode({"where": "characteristics is not null or aidname like '%Light%'", "geometry": "-92.5,41,-74.6,49.2",
            "geometryType": "esriGeometryEnvelope", "inSR": 4326, "outSR": 4326, "outFields": "*",
            "orderByFields": "objectid", "resultOffset": start, "resultRecordCount": 1000, "f": "json"})
        data, _ = fetch(f"{NOAA}/query?{q}")
        for f in data["features"]:
            a, g = f["attributes"], f["geometry"]
            rows.append(light(a["lightlistnumber"], a["aidname"], a["characteristics"], g["x"], g["y"],
                              a["aidheight"], a["aidrange"], a["structure"], a["remark"]))
        if not data.get("exceededTransferLimit"):
            break
        start += len(data["features"])
    return rows, edited.date().isoformat(), "U.S. Coast Guard Light List, NOAA copy"


def main():
    old = json.loads(OUT.read_text()) if OUT.exists() else {"lights": []}
    lit = {l["n"]: l["lit"] for l in old["lights"] if l.get("lit")}  # keep first-lit years
    for source in (from_navcen, from_noaa):
        try:
            rows, updated, label = source()
        except Exception as e:
            print(f"{source.__name__} failed: {e}", file=sys.stderr)
            continue
        rows = sorted((r for r in rows if r), key=lambda r: r["n"] or 0)
        if len(rows) < MINIMUM:
            print(f"{source.__name__} gave only {len(rows)} lights; not using it", file=sys.stderr)
            continue
        for r in rows:
            if r["n"] in lit: r["lit"] = lit[r["n"]]
        meta = {"label": "Present day", "source": label, "updated": updated, "partial": False}
        body = ",\n".join(json.dumps(r, separators=(",", ":")) for r in rows)
        OUT.write_text('{"meta":' + json.dumps(meta) + ',\n"lights":[\n' + body + "\n]}\n")
        print(f"{len(rows)} lights from {label}, dated {updated}")
        return 0
    print("No source worked; the existing list was left alone", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
