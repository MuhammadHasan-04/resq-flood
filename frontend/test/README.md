# Backend Test Folder

This folder contains the runnable backend test for the settlement-level routing engine.

The test uses:

- TU Wien SAR-derived flood-frequency raster,
- OSM Pakistan road and settlement data,
- Johi / Dadu pilot coordinates,
- the backend route engine from `../backend/settlement_route_engine.py`.

## Run From Windows

```powershell
cd C:\Users\ha797\Documents\Codex\2026-08-24\th\resqflood-prototype

C:\Users\ha797\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe test\test_settlement_route_backend.py
```

## Run From WSL

```bash
cd /mnt/c/Users/ha797/Documents/Codex/2026-08-24/th/resqflood-prototype

python3 test/test_settlement_route_backend.py
```

If WSL is missing packages:

```bash
python3 -m pip install numpy pillow
```

## Expected Result

The test should print that the backend passed and should show:

```text
preferred route: route2
route1: shortest but more flood-exposed
route2: slightly longer but lower flood-exposed
route3: alternate corridor
```

The test output JSON is saved at:

```text
outputs/routing_backend_tests/johi_dadu_backend_test_result.json
```
