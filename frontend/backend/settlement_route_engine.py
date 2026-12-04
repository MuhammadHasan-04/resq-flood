from __future__ import annotations

import argparse
import csv
import heapq
import json
import math
import struct
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image


PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parent
DEFAULT_OSM_ZIP = WORKSPACE_ROOT / "outputs" / "datasets" / "openstreetmap_geofabrik_pakistan" / "pakistan-latest-free.shp.zip"
DEFAULT_FLOOD_IMAGE = WORKSPACE_ROOT / "outputs" / "datasets" / "tu_wien_pakistan_2022" / "flood_frequency.tif"
DEFAULT_OUTPUT = PROJECT_ROOT / "outputs" / "routing_backend" / "route_result.json"

ROAD_LAYER = "gis_osm_roads_free_1"
PLACE_LAYER = "gis_osm_places_free_1"


@dataclass(frozen=True)
class RasterGeo:
    origin_x: float
    origin_y: float
    pixel_x: float
    pixel_y: float
    width: int
    height: int


def haversine_m(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    radius = 6371000.0
    lat1_rad, lat2_rad = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2) ** 2
    return 2 * radius * math.asin(math.sqrt(a))


def line_length_m(points: list[tuple[float, float]]) -> float:
    return sum(haversine_m(*points[i - 1], *points[i]) for i in range(1, len(points)))


def point_in_bbox(point: tuple[float, float], bbox: tuple[float, float, float, float]) -> bool:
    lon, lat = point
    min_lon, min_lat, max_lon, max_lat = bbox
    return min_lon <= lon <= max_lon and min_lat <= lat <= max_lat


def bbox_intersects(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])


def parse_pair(value: str) -> tuple[float, float]:
    first, second = value.split(",", 1)
    return float(first.strip()), float(second.strip())


def parse_bbox(value: str) -> tuple[float, float, float, float]:
    parts = [float(part.strip()) for part in value.split(",")]
    if len(parts) != 4:
        raise ValueError("bbox must be min_lon,min_lat,max_lon,max_lat")
    if parts[0] >= parts[2] or parts[1] >= parts[3]:
        raise ValueError("bbox min values must be lower than max values")
    return parts[0], parts[1], parts[2], parts[3]


def read_dbf_records(zip_file: zipfile.ZipFile, layer: str) -> list[dict[str, str]]:
    raw = zip_file.read(f"{layer}.dbf")
    record_count = struct.unpack("<I", raw[4:8])[0]
    header_len = struct.unpack("<H", raw[8:10])[0]
    record_len = struct.unpack("<H", raw[10:12])[0]
    fields: list[tuple[str, int]] = []
    pos = 32
    while raw[pos] != 0x0D:
        desc = raw[pos:pos + 32]
        name = desc[:11].split(b"\x00", 1)[0].decode("latin1").strip()
        size = desc[16]
        fields.append((name, size))
        pos += 32

    records = []
    for index in range(record_count):
        row = raw[header_len + index * record_len:header_len + (index + 1) * record_len]
        if not row or row[0:1] == b"*":
            records.append({})
            continue
        cursor = 1
        record = {}
        for name, size in fields:
            record[name] = row[cursor:cursor + size].decode("latin1", errors="ignore").strip()
            cursor += size
        records.append(record)
    return records


def iter_shapes(zip_file: zipfile.ZipFile, layer: str):
    raw = zip_file.read(f"{layer}.shp")
    pos = 100
    while pos < len(raw):
        if pos + 8 > len(raw):
            break
        rec_no, rec_len_words = struct.unpack(">2i", raw[pos:pos + 8])
        pos += 8
        body = raw[pos:pos + rec_len_words * 2]
        pos += rec_len_words * 2
        if len(body) < 4:
            continue
        shape_type = struct.unpack("<i", body[:4])[0]
        if shape_type == 1:
            x, y = struct.unpack("<2d", body[4:20])
            yield rec_no - 1, shape_type, (x, y), (x, y, x, y)
        elif shape_type in (3, 5):
            bbox = struct.unpack("<4d", body[4:36])
            part_count, point_count = struct.unpack("<2i", body[36:44])
            parts = list(struct.unpack(f"<{part_count}i", body[44:44 + part_count * 4]))
            points_offset = 44 + part_count * 4
            points = [
                struct.unpack("<2d", body[points_offset + i * 16:points_offset + i * 16 + 16])
                for i in range(point_count)
            ]
            lines = []
            for part_index, start in enumerate(parts):
                end = parts[part_index + 1] if part_index + 1 < len(parts) else len(points)
                lines.append(points[start:end])
            yield rec_no - 1, shape_type, lines, bbox


def load_osm_roads_and_places(osm_zip: Path, bbox: tuple[float, float, float, float]):
    roads = []
    places = []
    with zipfile.ZipFile(osm_zip) as zip_file:
        road_records = read_dbf_records(zip_file, ROAD_LAYER)
        for index, _, lines, shape_bbox in iter_shapes(zip_file, ROAD_LAYER):
            if not bbox_intersects(shape_bbox, bbox):
                continue
            record = road_records[index] if index < len(road_records) else {}
            for line in lines:
                clipped = [point for point in line if point_in_bbox(point, bbox)]
                if len(clipped) < 2:
                    continue
                roads.append({
                    "name": record.get("name") or record.get("ref") or record.get("fclass") or "road",
                    "class": record.get("fclass", ""),
                    "bridge": record.get("bridge", ""),
                    "points": clipped,
                    "length_m": line_length_m(clipped),
                })

        place_records = read_dbf_records(zip_file, PLACE_LAYER)
        for index, _, point, _ in iter_shapes(zip_file, PLACE_LAYER):
            if point_in_bbox(point, bbox):
                record = place_records[index] if index < len(place_records) else {}
                places.append({
                    "name": record.get("name") or "unnamed settlement",
                    "class": record.get("fclass", ""),
                    "point": point,
                })
    return roads, places


def read_geotiff_geo(image: Image.Image) -> RasterGeo:
    tags = image.tag_v2
    scale = tags.get(33550)
    tiepoints = tags.get(33922)
    if not scale or not tiepoints:
        raise ValueError("Flood image must be a georeferenced GeoTIFF with pixel scale and tiepoint tags.")
    pixel_x = float(scale[0])
    pixel_y = -abs(float(scale[1]))
    origin_x = float(tiepoints[3])
    origin_y = float(tiepoints[4])
    return RasterGeo(origin_x=origin_x, origin_y=origin_y, pixel_x=pixel_x, pixel_y=pixel_y, width=image.size[0], height=image.size[1])


def pixel_window_for_bbox(geo: RasterGeo, bbox: tuple[float, float, float, float]):
    min_lon, min_lat, max_lon, max_lat = bbox
    left = max(0, int(math.floor((min_lon - geo.origin_x) / geo.pixel_x)))
    right = min(geo.width, int(math.ceil((max_lon - geo.origin_x) / geo.pixel_x)))
    top = max(0, int(math.floor((max_lat - geo.origin_y) / geo.pixel_y)))
    bottom = min(geo.height, int(math.ceil((min_lat - geo.origin_y) / geo.pixel_y)))
    if left >= right or top >= bottom:
        raise ValueError("AOI bbox does not overlap the flood image.")
    return left, top, right, bottom


def otsu_threshold(values: np.ndarray) -> float:
    clean = values[np.isfinite(values)]
    if clean.size == 0:
        return 0.0
    hist, bin_edges = np.histogram(clean, bins=256)
    total = clean.size
    sum_total = float(np.dot(hist, bin_edges[:-1]))
    weight_background = 0.0
    sum_background = 0.0
    best_var = -1.0
    threshold = float(bin_edges[0])
    for index, count in enumerate(hist):
        weight_background += count
        if weight_background == 0:
            continue
        weight_foreground = total - weight_background
        if weight_foreground == 0:
            break
        sum_background += float(count * bin_edges[index])
        mean_background = sum_background / weight_background
        mean_foreground = (sum_total - sum_background) / weight_foreground
        between_var = weight_background * weight_foreground * (mean_background - mean_foreground) ** 2
        if between_var > best_var:
            best_var = between_var
            threshold = float(bin_edges[index])
    return threshold


def load_flood_array(
    flood_image: Path,
    bbox: tuple[float, float, float, float],
    image_mode: str,
    water_value: int,
):
    Image.MAX_IMAGE_PIXELS = None
    image = Image.open(flood_image)
    geo = read_geotiff_geo(image)
    left, top, right, bottom = pixel_window_for_bbox(geo, bbox)
    crop = image.crop((left, top, right, bottom))
    array = np.array(crop)

    if array.ndim == 3:
        # Use the first SAR/backscatter band for threshold demonstration.
        array = array[:, :, 0]

    if image_mode == "mask":
        flood_score = np.where(array == water_value, 100.0, 0.0)
        # TU Wien flood-frequency rasters already store 0-100 style frequency values.
        if array.max(initial=0) > 1 and water_value == -1:
            flood_score = np.clip(array.astype(float), 0, 100)
    elif image_mode == "frequency":
        flood_score = np.clip(array.astype(float), 0, 100)
    elif image_mode == "sar-otsu":
        threshold = otsu_threshold(array.astype(float))
        # Smooth water is usually darker/lower backscatter in SAR.
        flood_score = np.where(array.astype(float) <= threshold, 100.0, 0.0)
    else:
        raise ValueError(f"Unsupported image mode: {image_mode}")

    meta = {
        "left": left,
        "top": top,
        "origin_x": geo.origin_x,
        "origin_y": geo.origin_y,
        "pixel_x": geo.pixel_x,
        "pixel_y": geo.pixel_y,
        "width": right - left,
        "height": bottom - top,
    }
    return flood_score, meta


def sample_flood(flood: np.ndarray, meta: dict, lon: float, lat: float) -> float:
    col = int((lon - meta["origin_x"]) / meta["pixel_x"]) - meta["left"]
    row = int((lat - meta["origin_y"]) / meta["pixel_y"]) - meta["top"]
    if row < 0 or col < 0 or row >= flood.shape[0] or col >= flood.shape[1]:
        return 0.0
    value = float(flood[row, col])
    if not math.isfinite(value):
        return 0.0
    return max(0.0, min(100.0, value))


def score_road_flood(road: dict, flood: np.ndarray, meta: dict):
    values = []
    points = road["points"]
    for index in range(1, len(points)):
        a = points[index - 1]
        b = points[index]
        length = max(1.0, haversine_m(*a, *b))
        steps = max(2, min(80, int(length / 100)))
        for step in range(steps):
            fraction = step / (steps - 1)
            lon = a[0] + (b[0] - a[0]) * fraction
            lat = a[1] + (b[1] - a[1]) * fraction
            values.append(sample_flood(flood, meta, lon, lat))
    if not values:
        return {"mean": 0.0, "max": 0.0, "exposed_fraction": 0.0}
    exposed = [value for value in values if value > 0]
    return {
        "mean": float(sum(values) / len(values)),
        "max": float(max(values)),
        "exposed_fraction": float(len(exposed) / len(values)),
    }


def node_key(point: tuple[float, float], precision: int = 4) -> tuple[float, float]:
    return round(point[0], precision), round(point[1], precision)


def build_road_graph(roads: list[dict]):
    graph = defaultdict(list)
    edge_count = 0
    for road_index, road in enumerate(roads):
        for point_index in range(1, len(road["points"])):
            a = road["points"][point_index - 1]
            b = road["points"][point_index]
            start = node_key(a)
            end = node_key(b)
            length = haversine_m(*a, *b)
            if length < 3:
                continue
            flood_fraction = road["flood"]["exposed_fraction"]
            flood_mean = road["flood"]["mean"]
            flood_cost = length * (1.0 + 7.0 * flood_fraction + flood_mean / 20.0)
            edge = {
                "road_index": road_index,
                "road_name": road["name"],
                "road_class": road["class"],
                "from": start,
                "to": end,
                "length_m": length,
                "flood_cost": flood_cost,
                "flood_fraction": flood_fraction,
                "flood_mean": flood_mean,
                "points": [a, b],
            }
            graph[start].append((end, edge))
            graph[end].append((start, {**edge, "from": end, "to": start, "points": [b, a]}))
            edge_count += 1
    return graph, edge_count


def nearest_node(graph: dict, point: tuple[float, float]):
    best = None
    for node in graph.keys():
        distance = haversine_m(point[0], point[1], node[0], node[1])
        if best is None or distance < best[0]:
            best = (distance, node)
    return best


def dijkstra(graph: dict, start, end, weight_key: str, banned_edges: set[tuple] | None = None):
    banned_edges = banned_edges or set()
    seq = 0
    queue = [(0.0, seq, start, [])]
    seen = {}
    while queue:
        cost, _, node, path = heapq.heappop(queue)
        if node in seen and seen[node] <= cost:
            continue
        seen[node] = cost
        if node == end:
            return path
        for next_node, edge in graph.get(node, []):
            edge_id = tuple(sorted([edge["from"], edge["to"]]))
            if edge_id in banned_edges:
                continue
            seq += 1
            heapq.heappush(queue, (cost + edge[weight_key], seq, next_node, path + [edge]))
    return []


def route_stats(path: list[dict]):
    length_m = sum(edge["length_m"] for edge in path)
    exposed_m = sum(edge["length_m"] * edge["flood_fraction"] for edge in path)
    weighted_flood = sum(edge["flood_mean"] * edge["length_m"] for edge in path)
    return {
        "length_km": round(length_m / 1000, 3),
        "flood_exposed_km": round(exposed_m / 1000, 3),
        "mean_flood_score": round(weighted_flood / length_m if length_m else 0, 3),
        "edge_count": len(path),
    }


def route_points(path: list[dict]) -> list[dict]:
    points: list[tuple[float, float]] = []
    for edge in path:
        if not points:
            points.extend(edge["points"])
        else:
            points.append(edge["points"][-1])
    return [{"lon": round(lon, 7), "lat": round(lat, 7)} for lon, lat in points]


def compute_routes(
    bbox: tuple[float, float, float, float],
    start: tuple[float, float],
    end: tuple[float, float],
    flood_image: Path,
    osm_zip: Path,
    image_mode: str,
    water_value: int,
):
    roads, places = load_osm_roads_and_places(osm_zip, bbox)
    flood, flood_meta = load_flood_array(flood_image, bbox, image_mode=image_mode, water_value=water_value)
    for road in roads:
        road["flood"] = score_road_flood(road, flood, flood_meta)

    graph, graph_edges = build_road_graph(roads)
    start_node = nearest_node(graph, start)
    end_node = nearest_node(graph, end)
    if start_node is None or end_node is None:
        raise ValueError("Could not snap start or end point to local road graph.")

    shortest = dijkstra(graph, start_node[1], end_node[1], "length_m")
    lower_exposure = dijkstra(graph, start_node[1], end_node[1], "flood_cost")
    alternatives = [
        ("route1", "Shortest available route", shortest),
        ("route2", "Lower flood-exposure route", lower_exposure),
    ]
    if shortest:
        longest_shortest_edges = sorted(shortest, key=lambda edge: edge["length_m"], reverse=True)
        banned = {tuple(sorted([edge["from"], edge["to"]])) for edge in longest_shortest_edges[: max(1, len(longest_shortest_edges) // 5)]}
        alternate = dijkstra(graph, start_node[1], end_node[1], "flood_cost", banned_edges=banned)
        if alternate:
            alternatives.append(("route3", "Alternate corridor", alternate))

    routes = []
    for route_id, label, path in alternatives:
        if not path:
            continue
        routes.append({
            "id": route_id,
            "label": label,
            "stats": route_stats(path),
            "geometry": route_points(path),
        })

    if not routes:
        raise ValueError("No connected route found inside the selected bbox.")

    preferred = min(routes, key=lambda route: route["stats"]["flood_exposed_km"])
    return {
        "input": {
            "bbox": bbox,
            "start": {"lon": start[0], "lat": start[1]},
            "end": {"lon": end[0], "lat": end[1]},
            "flood_image": str(flood_image),
            "image_mode": image_mode,
        },
        "evidence": {
            "road_segments_in_bbox": len(roads),
            "settlement_points_in_bbox": len(places),
            "graph_nodes": len(graph),
            "graph_edges": graph_edges,
            "roads_with_flood_overlap_gt_5pct": sum(1 for road in roads if road["flood"]["exposed_fraction"] > 0.05),
            "start_snap_m": round(start_node[0], 2),
            "end_snap_m": round(end_node[0], 2),
        },
        "preferred_route_id": preferred["id"],
        "routes": routes,
        "nearby_settlements": [
            {"name": place["name"], "class": place["class"], "lon": round(place["point"][0], 6), "lat": round(place["point"][1], 6)}
            for place in places[:100]
        ],
    }


def write_route_csv(result: dict, output_json: Path):
    csv_path = output_json.with_suffix(".routes.csv")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "label", "length_km", "flood_exposed_km", "mean_flood_score", "edge_count"])
        writer.writeheader()
        for route in result["routes"]:
            writer.writerow({"id": route["id"], "label": route["label"], **route["stats"]})
    return csv_path


def main():
    parser = argparse.ArgumentParser(description="Settlement-level flood-aware route engine.")
    parser.add_argument("--bbox", required=True, help="min_lon,min_lat,max_lon,max_lat")
    parser.add_argument("--start", required=True, help="start lon,lat")
    parser.add_argument("--end", required=True, help="end lon,lat")
    parser.add_argument("--flood-image", default=str(DEFAULT_FLOOD_IMAGE), help="GeoTIFF flood mask/frequency/SAR image")
    parser.add_argument("--osm-zip", default=str(DEFAULT_OSM_ZIP), help="Geofabrik OSM shapefile ZIP")
    parser.add_argument("--image-mode", choices=["frequency", "mask", "sar-otsu"], default="frequency")
    parser.add_argument("--water-value", type=int, default=-1, help="Flood/water pixel value when --image-mode mask")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT), help="Output JSON path")
    args = parser.parse_args()

    result = compute_routes(
        bbox=parse_bbox(args.bbox),
        start=parse_pair(args.start),
        end=parse_pair(args.end),
        flood_image=Path(args.flood_image),
        osm_zip=Path(args.osm_zip),
        image_mode=args.image_mode,
        water_value=args.water_value,
    )
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    csv_path = write_route_csv(result, output)
    print(json.dumps({
        "output_json": str(output),
        "output_csv": str(csv_path),
        "preferred_route_id": result["preferred_route_id"],
        "route_count": len(result["routes"]),
        "evidence": result["evidence"],
    }, indent=2))


if __name__ == "__main__":
    main()
