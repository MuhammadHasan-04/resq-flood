from __future__ import annotations

import json
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from backend.settlement_route_engine import compute_routes  # noqa: E402


WORKSPACE_ROOT = PROJECT_ROOT.parent
OSM_ZIP = WORKSPACE_ROOT / "outputs" / "datasets" / "openstreetmap_geofabrik_pakistan" / "pakistan-latest-free.shp.zip"
FLOOD_IMAGE = WORKSPACE_ROOT / "outputs" / "datasets" / "tu_wien_pakistan_2022" / "flood_frequency.tif"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "routing_backend_tests"
OUTPUT_JSON = OUTPUT_DIR / "johi_dadu_backend_test_result.json"


def main() -> None:
    result = compute_routes(
        bbox=(67.35, 26.45, 68.05, 27.05),
        start=(67.775, 26.735),
        end=(67.615, 26.690),
        flood_image=FLOOD_IMAGE,
        osm_zip=OSM_ZIP,
        image_mode="frequency",
        water_value=-1,
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")

    routes = {route["id"]: route for route in result["routes"]}

    assert result["preferred_route_id"] == "route2", "Expected route2 to be preferred"
    assert len(result["routes"]) == 3, "Expected three route options"
    assert result["evidence"]["road_segments_in_bbox"] > 1000, "Expected real OSM road coverage"
    assert result["evidence"]["settlement_points_in_bbox"] > 100, "Expected settlement/place points"
    assert routes["route2"]["stats"]["flood_exposed_km"] < routes["route1"]["stats"]["flood_exposed_km"], (
        "Lower exposure route should have less flood-exposed distance than shortest route"
    )

    print("Settlement routing backend test passed.")
    print(f"Output JSON: {OUTPUT_JSON}")
    print(f"Preferred route: {result['preferred_route_id']}")
    for route in result["routes"]:
        stats = route["stats"]
        print(
            f"{route['id']} | {route['label']} | "
            f"{stats['length_km']} km total | {stats['flood_exposed_km']} km flood-exposed"
        )


if __name__ == "__main__":
    main()
