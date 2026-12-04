from __future__ import annotations

import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse

import numpy as np
from PIL import Image

from settlement_route_engine import (
    DEFAULT_FLOOD_IMAGE,
    DEFAULT_OSM_ZIP,
    compute_routes,
    pixel_window_for_bbox,
    read_geotiff_geo,
)


DEFAULT_BBOX = (67.35, 26.45, 68.05, 27.05)
DEFAULT_START = (67.775, 26.735)
DEFAULT_END = (67.615, 26.690)
HOST = "127.0.0.1"
PORT = 8001


def normalize_point(point: dict, bbox: tuple[float, float, float, float]) -> dict:
    min_lon, min_lat, max_lon, max_lat = bbox
    lon = point["lon"]
    lat = point["lat"]
    return {
        "lon": lon,
        "lat": lat,
        "x": round((lon - min_lon) / (max_lon - min_lon) * 100, 4),
        "y": round(100 - (lat - min_lat) / (max_lat - min_lat) * 100, 4),
    }


def flood_crop_data_url(
    flood_image: Path = DEFAULT_FLOOD_IMAGE,
    bbox: tuple[float, float, float, float] = DEFAULT_BBOX,
) -> str:
    Image.MAX_IMAGE_PIXELS = None
    image = Image.open(flood_image)
    geo = read_geotiff_geo(image)
    window = pixel_window_for_bbox(geo, bbox)
    crop = image.crop(window)
    array = np.array(crop).astype(float)
    array = np.nan_to_num(array, nan=0.0, posinf=0.0, neginf=0.0)
    array = np.clip(array, 0, 100)

    # Colorize the real TU Wien flood-frequency raster: darker dry pixels,
    # stronger blue/cyan where flood evidence is higher.
    scaled = (array / 100.0)
    rgb = np.zeros((array.shape[0], array.shape[1], 3), dtype=np.uint8)
    rgb[..., 0] = (238 - scaled * 145).astype(np.uint8)
    rgb[..., 1] = (234 - scaled * 55).astype(np.uint8)
    rgb[..., 2] = (220 + scaled * 35).astype(np.uint8)
    rgb[array <= 0] = np.array([235, 232, 218], dtype=np.uint8)

    preview = Image.fromarray(rgb, mode="RGB")
    preview.thumbnail((1200, 900), Image.Resampling.BILINEAR)
    buffer = BytesIO()
    preview.save(buffer, format="PNG", optimize=True)
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def run_default_routing() -> dict:
    result = compute_routes(
        bbox=DEFAULT_BBOX,
        start=DEFAULT_START,
        end=DEFAULT_END,
        flood_image=DEFAULT_FLOOD_IMAGE,
        osm_zip=DEFAULT_OSM_ZIP,
        image_mode="frequency",
        water_value=-1,
    )

    routes = []
    for route in result["routes"]:
        routes.append(
            {
                "id": route["id"],
                "label": route["label"],
                "stats": route["stats"],
                "points": [normalize_point(point, DEFAULT_BBOX) for point in route["geometry"]],
            }
        )

    return {
        "pilot": "Johi / Dadu settlement routing pilot",
        "bbox": DEFAULT_BBOX,
        "start": normalize_point(result["input"]["start"], DEFAULT_BBOX),
        "end": normalize_point(result["input"]["end"], DEFAULT_BBOX),
        "preferredRouteId": result["preferred_route_id"],
        "evidence": result["evidence"],
        "routes": routes,
        "floodImage": flood_crop_data_url(),
    }


class RoutingHandler(BaseHTTPRequestHandler):
    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self.write_json({"status": "ok", "service": "ResQFlood routing backend"})
            return
        if parsed.path == "/api/route":
            self.handle_route()
            return
        self.send_error(404, "Not found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/route":
            self.handle_route()
            return
        self.send_error(404, "Not found")

    def handle_route(self) -> None:
        try:
            self.write_json(run_default_routing())
        except Exception as exc:
            self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps({"error": str(exc)}).encode("utf-8"))

    def write_json(self, payload: dict) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        print(f"[routing-backend] {self.address_string()} - {format % args}")


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), RoutingHandler)
    print(f"ResQFlood routing backend running at http://{HOST}:{PORT}")
    print("Endpoint: GET http://127.0.0.1:8001/api/route")
    server.serve_forever()


if __name__ == "__main__":
    main()
