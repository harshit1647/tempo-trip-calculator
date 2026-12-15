"""Build tolls.json (compact) from the open India toll plaza dataset.

Source: https://github.com/ForceGT/india-toll-plazas (NHAI RajMargyatra rates + state plazas).
Usage: python scripts/build_tolls.py [path-or-url-of-latest.json]
"""
import json, sys, urllib.request

SRC = "https://raw.githubusercontent.com/ForceGT/india-toll-plazas/main/data/latest.json"

def rate(v):
    try:
        f = float(v)
        return int(round(f)) if f > 0 else None
    except (TypeError, ValueError):
        return None

def main():
    src = sys.argv[1] if len(sys.argv) > 1 else SRC
    if src.startswith("http"):
        raw = urllib.request.urlopen(src, timeout=120).read().decode("utf-8")
    else:
        raw = open(src, encoding="utf-8").read()
    rows, dates = [], []
    for x in json.loads(raw):
        if x.get("active") is False:
            continue
        try:
            lat, lon = float(x["latitude"]), float(x["longitude"])
        except (TypeError, ValueError, KeyError):
            continue
        if not (6 < lat < 37 and 68 < lon < 98):
            continue
        name = (x.get("tollplaza_name") or "").strip()
        closed = "close loop" in name.lower() or "closed loop" in name.lower()
        rows.append([
            name, (x.get("nh_no") or "").strip(), round(lat, 5), round(lon, 5),
            rate(x.get("car_single")), rate(x.get("car_return")),
            rate(x.get("lcv_single")), rate(x.get("lcv_return")),
            rate(x.get("bus_single")), rate(x.get("bus_return")),
            1 if closed else 0,
            x.get("data_source") or "", x.get("data_confidence") or "",
        ])
        if x.get("last_updated"):
            dates.append(x["last_updated"][:10])
    out = {
        "updated": max(dates) if dates else "",
        "fields": ["name", "nh", "lat", "lon", "car", "carR", "lcv", "lcvR", "bus", "busR", "closedLoop", "source", "confidence"],
        "plazas": rows,
    }
    with open("tolls.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
    print(len(rows), "plazas, data updated", out["updated"])

if __name__ == "__main__":
    main()
