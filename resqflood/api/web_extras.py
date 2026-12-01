"""Extras of the web service: saved results with downloads (GeoTIFF, GeoJSON, PDF summary) and relief routing on a
detected flood map.

  save_result(res, name)            -> result id + list of files in outputs/WEB_RESULTS/<id>/
  route_on_result(id, start, end)   -> road routes between two places on that flood map (Gulsher's routing engine,
                                       ../resqflood-prototype/backend/settlement_route_engine.py, OSM roads)
"""
from __future__ import annotations

import json
import math
import re
import sys
import time
import uuid
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT.parent / "outputs"
RESULTS = OUT / "WEB_RESULTS"
ROUTING_DIR = ROOT.parent / "resqflood-prototype" / "backend"
FLOOD_CLASSES = (2, 4)          # flood, flood inside the seasonal corridor
CLASS_NAMES = {0: "dry", 1: "possible flood (not counted)", 2: "flood", 3: "permanent water", 4: "flood in the seasonal/river corridor",
               5: "already dark in the dry season (not flood)", 255: "no data"}
PLACE_RANK = {"city": 0, "town": 1, "suburb": 2, "village": 3, "hamlet": 4, "locality": 5}


def _safe(s):
    return re.sub(r"[^\w\-.]", "_", str(s))[:80] or "result"


def save_result(res, name, live=None) -> dict:
    """Write the downloads of one detection; returns dict(id, files) (files = names that exist)."""
    from PIL import Image
    from resqflood import render
    rid = uuid.uuid4().hex[:12]
    d = RESULTS / rid
    d.mkdir(parents=True, exist_ok=True)
    files = []
    Image.fromarray(render.overlay(res)).save(d / "flood_map.png")
    files.append("flood_map.png")
    summ = {k: res.get(k) for k in ("verdict", "verdict_level", "verdict_reason", "mode", "flood_km2", "flood_pct",
                                    "verdict_flood_km2", "river_corridor_flood_km2", "permanent_water_km2",
                                    "seasonal_water_km2", "unchanged_km2", "permanent_water_source", "valid_pct",
                                    "bounds", "notes")}
    summ.update(name=name, created=time.strftime("%Y-%m-%d %H:%M"), live=live, classes=CLASS_NAMES)
    (d / "summary.json").write_text(json.dumps(summ, indent=2, default=str), encoding="utf8")
    files.append("summary.json")
    T, crs = res.get("transform"), res.get("crs")
    if T is not None and crs is not None:
        import rasterio
        from rasterio import features
        H, W = res["classes"].shape
        prof = dict(driver="GTiff", height=H, width=W, count=1, crs=crs, transform=T)
        with rasterio.open(d / "flood_classes.tif", "w", dtype="uint8", nodata=255, compress="deflate", **prof) as o:
            o.write(res["classes"], 1)
            o.update_tags(values="; ".join(f"{k} {v}" for k, v in CLASS_NAMES.items()))
        files.append("flood_classes.tif")
        flood = np.isin(res["classes"], FLOOD_CLASSES)
        # uncompressed 0/1 mask: read by the routing engine (PIL)
        with rasterio.open(d / "flood_mask01.tif", "w", dtype="uint8", **prof) as o:
            o.write(flood.astype("uint8"), 1)
        feats = []
        for k in (2, 4, 3):
            m = res["classes"] == k
            if not m.any():
                continue
            for geom, _ in features.shapes(m.astype("uint8"), mask=m, transform=T):
                feats.append(dict(type="Feature", geometry=geom, properties=dict(cls=k, label=CLASS_NAMES[k])))
        (d / "flood_areas.geojson").write_text(json.dumps(dict(type="FeatureCollection", features=feats)), encoding="utf8")
        files.append("flood_areas.geojson")
    _pdf(res, name, live, d / "flood_report.pdf")
    files.append("flood_report.pdf")
    return dict(id=rid, files=files)


def _pdf(res, name, live, path):
    """One-page A4 summary: verdict, numbers, the two maps, the notes."""
    from PIL import Image, ImageDraw, ImageFont
    from resqflood import render
    W, H = 1240, 1754                                       # A4 at 150 dpi
    page = Image.new("RGB", (W, H), "white")
    g = ImageDraw.Draw(page)

    def font(sz):
        for f in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "arial.ttf"):
            try:
                return ImageFont.truetype(f, sz)
            except OSError:
                pass
        return ImageFont.load_default()
    big, mid, small = font(44), font(26), font(21)
    g.text((60, 50), "ResQFlood flood detection report", fill=(15, 40, 60), font=big)
    g.text((60, 112), f"{name}  ·  made {time.strftime('%d %b %Y %H:%M')}", fill=(90, 90, 90), font=small)
    level = res.get("verdict_level") or res["verdict"]
    col = {"FLOOD DETECTED": (200, 20, 30), "SMALL FLOOD - CHECK": (210, 120, 0),
           "RIVER IN HIGH FLOOD": (20, 90, 200)}.get(level, (20, 120, 60))
    g.rectangle((60, 160, W - 60, 250), fill=col)
    g.text((80, 180), level, fill="white", font=big)
    y = 270
    g.text((60, y), res.get("verdict_reason", ""), fill=(30, 30, 30), font=small)
    y += 45
    rows = [("Flood area", f"{res['flood_km2']:.2f} km² ({res['flood_pct']:.1f} % of the image)"),
            ("Counted for the verdict", f"{res['verdict_flood_km2']:.2f} km² (outside the river's normal area)"),
            ("Flood inside the river corridor", f"{res.get('river_corridor_flood_km2', 0):.2f} km²"),
            ("Permanent water (not flood)", f"{res['permanent_water_km2']:.2f} km² ({res['permanent_water_source']})"),
            ("Already dark in the dry season", f"{res.get('unchanged_km2', 0):.2f} km²"),
            ("Method", res["mode"])]
    if live:
        rows = [("Satellite pass", f"{live.get('platform', '')} {live.get('datetime', '')} UTC, "
                                   f"{live.get('direction', '')} orbit {live.get('relative_orbit', '')}"),
                ("Place", f"{live.get('place', '')}, {live.get('province', '')} ({live.get('lat', 0):.4f} N, "
                          f"{live.get('lon', 0):.4f} E), {live.get('size_km', '')} km window")] + rows
    if res.get("bounds"):
        b = res["bounds"]
        rows.append(("Area (W, S, E, N)", ", ".join(f"{x:.4f}" for x in b)))
    for k, v in rows:
        g.text((60, y), k, fill=(90, 90, 90), font=small)
        g.text((470, y), str(v)[:70], fill=(20, 20, 20), font=small)
        y += 34
    y += 15
    side = (W - 150) // 2
    for k, (title, im) in enumerate([("Radar (Sentinel-1 VV, speckle filtered)", render.sar_gray(res["vv_lee_db"], res["valid"])),
                                     ("Flood map", render.overlay(res))]):
        x = 60 + k * (side + 30)
        g.text((x, y), title, fill=(40, 40, 40), font=small)
        page.paste(Image.fromarray(np.asarray(im).astype("uint8")).resize((side, side), Image.BILINEAR), (x, y + 32))
    y += side + 50
    x = 60
    for c, lab in [((225, 25, 35), "flood"), ((255, 170, 0), "possible (not counted)"), ((30, 90, 225), "permanent water"),
                   ((0, 200, 210), "river corridor"), ((150, 105, 60), "dark in dry season")]:
        g.rectangle((x, y + 4, x + 22, y + 26), fill=c)
        g.text((x + 30, y), lab, fill=(40, 40, 40), font=small)
        x += 30 + int(g.textlength(lab, font=small)) + 30
    y += 50
    g.text((60, y), "Notes", fill=(15, 40, 60), font=mid)
    y += 38
    for n in res["notes"]:
        words, line = ["·"] + str(n).split(), ""
        for w_ in words:
            if g.textlength(line + " " + w_, font=small) > W - 150:
                g.text((80, y), line, fill=(50, 50, 50), font=small)
                y, line = y + 28, w_
            else:
                line = (line + " " + w_).strip()
        g.text((80, y), line, fill=(50, 50, 50), font=small)
        y += 34
        if y > H - 120:
            break
    g.text((60, H - 70), "ResQFlood, FYP F26-163, FAST-NUCES Islamabad. Automatic radar result: confirm on the ground.", fill=(120, 120, 120), font=small)
    page.save(path, "PDF", resolution=150)


def result_dir(rid) -> Path:
    if not re.fullmatch(r"[0-9a-f]{12}", rid or ""):
        raise ValueError("bad result id")
    d = RESULTS / rid
    if not d.is_dir():
        raise FileNotFoundError(rid)
    return d


def _fix_text(s):
    """The OSM shapefile names are UTF-8 but the DBF reader decodes them as Latin-1."""
    try:
        return s.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return s


def _engine():
    if str(ROUTING_DIR) not in sys.path:
        sys.path.insert(0, str(ROUTING_DIR))
    import settlement_route_engine as E
    return E


def _km(a, b):
    return 6371.0 * 2 * math.asin(math.sqrt(math.sin(math.radians(b[1] - a[1]) / 2) ** 2 + math.cos(math.radians(a[1]))
                                            * math.cos(math.radians(b[1])) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2))


def _osm(rid, bbox):
    """OSM roads and places in the result window (read once per result, ~8 s, then cached as JSON)."""
    E = _engine()
    cache = result_dir(rid) / "osm.json"
    if cache.exists():
        o = json.loads(cache.read_text(encoding="utf8"))
        for r in o["roads"]:
            r["points"] = [tuple(q) for q in r["points"]]
        return o["roads"], o["places"]
    roads, places = E.load_osm_roads_and_places(E.DEFAULT_OSM_ZIP, tuple(bbox))
    for r in roads:
        r["name"] = _fix_text(r["name"])
    places = sorted([dict(name=_fix_text(p["name"]), cls=p["class"], lon=round(p["point"][0], 6),
                          lat=round(p["point"][1], 6)) for p in places],
                    key=lambda p: (PLACE_RANK.get(p["cls"], 9), p["name"]))
    cache.write_text(json.dumps(dict(roads=roads, places=places), ensure_ascii=False), encoding="utf8")
    return roads, places


def _components(graph):
    comp, k = {}, 0
    for n in graph:
        if n in comp:
            continue
        stack = [n]
        comp[n] = k
        while stack:
            u = stack.pop()
            for v, _ in graph[u]:
                if v not in comp:
                    comp[v] = k
                    stack.append(v)
        k += 1
    return comp


def route_on_result(rid, start=None, end=None) -> dict:
    """Routes between two points (lon, lat) on the flood map of result `rid` (flood-aware Dijkstra of Gulsher's
    routing engine on OSM roads). Without points: from the largest settlement on the main road network to the
    important settlement farthest from it on the same network."""
    E = _engine()
    d = result_dir(rid)
    summ = json.loads((d / "summary.json").read_text(encoding="utf8"))
    if not summ.get("bounds") or not (d / "flood_mask01.tif").exists():
        raise ValueError("this result has no location, so it cannot be routed")
    bbox = tuple(summ["bounds"])
    t0 = time.time()
    roads, places = _osm(rid, bbox)
    if not roads:
        raise ValueError("no OpenStreetMap roads in this window")
    flood, meta = E.load_flood_array(d / "flood_mask01.tif", bbox, image_mode="mask", water_value=1)
    for r in roads:
        r["flood"] = E.score_road_flood(r, flood, meta)
    graph, n_edges = E.build_road_graph(roads)
    comp = _components(graph)
    sizes = {}
    for c in comp.values():
        sizes[c] = sizes.get(c, 0) + 1
    main = max(sizes, key=sizes.get)
    sub = {n: [(v, e) for v, e in graph[n]] for n in graph if comp[n] == main}

    def snap(pt):
        return E.nearest_node(sub, pt)
    names = ["chosen on the map", "chosen on the map"]
    if start is None or end is None:
        cand = [p for p in places if p["name"] != "unnamed settlement"] or places
        cand = [p for p in cand if snap((p["lon"], p["lat"]))[0] < 1500][:15]
        if len(cand) < 2:
            raise ValueError("fewer than two settlements near the main road network in this window: give a start "
                             "and an end point")
        a = cand[0]
        b = max(cand[1:], key=lambda p: _km((a["lon"], a["lat"]), (p["lon"], p["lat"])))
        start, end, names = (a["lon"], a["lat"]), (b["lon"], b["lat"]), [a["name"], b["name"]]
    s_node, e_node = snap(tuple(start)), snap(tuple(end))
    shortest = E.dijkstra(sub, s_node[1], e_node[1], "length_m")
    safer = E.dijkstra(sub, s_node[1], e_node[1], "flood_cost")
    alts = [("route1", "Shortest route (ignores the flood)", shortest),
            ("route2", "Flood-aware route (avoids flooded roads)", safer)]
    routes = [dict(id=i, label=lab, stats=E.route_stats(pth), points=E.route_points(pth)) for i, lab, pth in alts if pth]
    if not routes:
        raise ValueError("no road connection between the two points")
    # fewest km under water; on a tie the flood-aware route (route2)
    preferred = min(routes, key=lambda r: (r["stats"]["flood_exposed_km"], r["stats"]["length_km"], r["id"] != "route2"))["id"]
    flooded = [dict(name=r["name"], cls=r["class"], bridge=r.get("bridge", ""), frac=round(r["flood"]["exposed_fraction"], 2),
                    points=[[round(x, 6), round(y, 6)] for x, y in r["points"]])
               for r in roads if r["flood"]["exposed_fraction"] >= 0.3]
    ev = dict(roads_in_window=len(roads), road_km=round(sum(r["length_m"] for r in roads) / 1000, 1),
              flooded_roads=len(flooded), flooded_road_km=round(sum(r["length_m"] * r["flood"]["exposed_fraction"]
                                                                     for r in roads) / 1000, 1),
              flooded_bridges=sum(1 for r in roads if r.get("bridge") == "T" and r["flood"]["exposed_fraction"] > 0),
              graph_nodes=len(graph), main_network_nodes=len(sub), start_snap_m=round(s_node[0]), end_snap_m=round(e_node[0]))
    return dict(bbox=bbox, start=dict(lon=start[0], lat=start[1], name=names[0]),
                end=dict(lon=end[0], lat=end[1], name=names[1]), preferred=preferred, routes=routes,
                flooded_roads=flooded[:400], evidence=ev, places=places[:60], seconds=round(time.time() - t0, 1))
