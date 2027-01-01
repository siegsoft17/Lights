"""Turn the Canadian Coast Guard "List of Lights - Inland Waters" PDF into data/canada.json and data/racons.json.

    pip install pdfplumber
    python tools/import_canada.py iwvolumee.pdf

Get the PDF from https://www.notmar.gc.ca/list-lights  Heights become feet and ranges statute miles.
"""
import json, pathlib, re, sys
import pdfplumber

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "canada.json"
WATERS = ("ST. LAWRENCE SEAWAY", "LAKE ONTARIO", "WELLAND CANAL", "LAKE ERIE", "DETROIT RIVER", "LAKE ST. CLAIR",
          "ST. CLAIR RIVER", "LAKE HURON", "GEORGIAN BAY", "NORTH CHANNEL", "ST. JOSEPH CHANNEL", "ST. MARYS RIVER", "LAKE SUPERIOR")
COLS = [("no", 40), ("name", 89.5), ("loc", 166), ("char", 234), ("focal", 301), ("range", 331), ("desc", 369), ("rem", 460)]


def column(x):
    return [n for n, a in COLS if x >= a - 1][-1] if x >= 39 else None


def lines(words):
    out = []
    for w in sorted(words, key=lambda w: (round(w["top"]), w["x0"])):
        if out and abs(out[-1][0] - w["top"]) < 3: out[-1][1].append(w["text"])
        else: out.append((w["top"], [w["text"]]))
    return [" ".join(t) for _, t in out]


def dms(s, neg):
    m = re.fullmatch(r"(\d{2,3}) (\d{2}) (\d{2}(?:\.\d+)?)", s)
    return m and (-1 if neg else 1) * (int(m[1]) + int(m[2]) / 60 + float(m[3]) / 3600)


def racons(pdf):
    """Radar beacons, from the annex at the back of the book."""
    out = []
    for page in pdf.pages:
        text = page.extract_text() or ""
        if "ANNEX – RADAR BEACONS" not in text: continue
        rows = text.split("\n")
        for a, b in zip(rows, rows[1:]):
            m = re.match(r"([\d.]+) (.+?) (\d\d \d\d [\d.]+) ([A-Z]) (.+?) Bands? (.*)", a)
            n = m and re.match(r"(\d{3} \d\d [\d.]+) \([ .–-]+\) ?(.*)", b)
            if not n: continue
            o = {"n": m[1], "name": m[2], "x": round(dms(n[1], 1), 5), "y": round(dms(m[3], 0), 5), "m": m[4], "bands": m[5], "season": (m[6] + " " + n[2]).strip()}
            # the map starts at Cornwall, and one Hudson Bay racon is filed under the St. Clair River
            if 41 < o["y"] < 49.5 and -93 < o["x"] < -74.6: out.append(o)
    return out


def main(path):
    rows, problems, east, water, edition = [], [], [], None, None
    with pdfplumber.open(path) as pdf:
        beacons = racons(pdf)
        for page in pdf.pages:
            text = page.extract_text() or ""
            m = re.search(r"Last correction: Monthly Edn (\d\d)/(\d{4})", text)
            if m: edition = max(edition or "", f"{m[2]}-{m[1]}")
            words = page.extract_words(keep_blank_chars=False, x_tolerance=1.5)
            if not re.search(r"Focal", text) or "Characteristics" not in text: continue
            head = [w for w in words if 119 < w["top"] < 152]
            title = " ".join(w["text"] for w in sorted(head, key=lambda w: w["x0"]) if w["text"].upper() == w["text"] and w["x0"] > 120)
            body = [w for w in words if w["top"] < 735]
            marks = [w for w in body if w["x0"] < 89 and w["top"] > 125 and re.fullmatch(r"\d+(\.\d+)?", w["text"])]
            for name in WATERS:
                if name in title: water = title
            if title and not any(n in title for n in WATERS) and re.search(r"[A-Z]{4}", title): water = None
            if not water: continue
            # a place name set at the left margin starts a new group, so it also ends the entry above it
            heads = [w["top"] for w in body if w["x0"] < 60 and w["top"] > 125 and not re.search(r"\d", w["text"])]
            stops = sorted([m["top"] for m in marks] + heads + [735])
            for mk in marks:
                end = min(t for t in stops if t > mk["top"] + 3)
                cell = {n: [] for n, _ in COLS}
                for w in body:
                    if mk["top"] - 3 <= w["top"] < end - 3 and column(w["x0"]): cell[column(w["x0"])].append(w)
                c = {k: lines(v) for k, v in cell.items()}
                lat = [dms(s, 0) for s in c["loc"] if re.match(r"\d\d \d\d ", s) and s[:2] in ("41", "42", "43", "44", "45", "46", "47", "48", "49")]
                lon = [dms(s, 1) for s in c["loc"] if re.match(r"0[78-9]\d ", s)]
                char = re.sub(r"\.{3,}", "", " ".join(c["char"])).strip()
                char = re.sub(r"\s+", " ", re.sub(r"(Fl|Q|Mo|Oc)\s*\((.*?)\)", r"\1 (\2)", char))
                name = re.sub(r"\s*Racon .*", "", " ".join(c["name"]))
                if len(lat) != 1 or len(lon) != 1 or None in lat + lon or not char:
                    problems.append((page.page_number, mk["text"], name, char, c["loc"])); continue
                num = lambda k: next((float(s) for s in c[k] if re.fullmatch(r"\d+(\.\d+)?", s)), None)
                desc = [s for s in c["desc"] if not re.fullmatch(r"[\d.]+", s) and not re.fullmatch(r"\.+", s)]
                o = {"n": mk["text"], "name": name, "c": char, "x": round(lon[0], 5), "y": round(lat[0], 5), "ca": 1}
                if num("focal"): o["h"] = round(num("focal") * 3.28084)
                if num("range"): o["nom"] = num("range"); o["r"] = round(num("range") * 1.15078)
                if "buoy" in name.lower(): o["b"] = 1
                if desc: o["structure"] = re.sub(r"\.{4,}", "", " ".join(desc)).strip()
                rem = re.sub(r"\.{4,}", "", " ".join(c["rem"])).strip()
                if rem: o["note"] = rem
                if o["x"] >= -74.6: east.append(o)
                else: rows.append((water, o))
    meta = {"source": "Canadian Coast Guard List of Lights, Buoys and Fog Signals, Inland Waters", "updated": edition}
    OUT.write_text('{"meta":' + json.dumps(meta) + ',\n"lights":[\n' + ",\n".join(json.dumps(o, separators=(",", ":"), ensure_ascii=False) for _, o in rows) + "\n]}\n", encoding="utf-8")
    OUT.with_name("racons.json").write_text("[\n" + ",\n".join(json.dumps(o, separators=(",", ":"), ensure_ascii=False) for o in beacons) + "\n]\n", encoding="utf-8")
    print(len(beacons), "racons")
    print(len(rows), "lights;", len(east), "left out east of the lakes; corrected to", edition)
    return rows, problems


if __name__ == "__main__":
    _, bad = main(sys.argv[1])
    print(len(bad), "entries not used:")
    for b in bad: print("  page", *b)
