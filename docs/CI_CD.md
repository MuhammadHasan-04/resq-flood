# CI/CD pipeline

ResQFlood is built, tested and deployed by GitHub Actions on every push (`.github/workflows/ci-cd.yml`).
Results: the **Actions** tab of https://github.com/MuhammadHasan-04/resq-flood.

## What runs, and when

| Job | Runs on | What it checks |
|---|---|---|
| Python tests and service smoke test | every push and pull request | `pytest` (unit tests in `tests/`); starts the detection service and runs `scripts/ci_smoke_test.py` against it (11 checks, threshold mode: no model weights or data on the runner) |
| Web page type check and build | every push and pull request | `npm run typecheck` and `npm run build` in `frontend/`; the built page is kept as an artifact |
| Build, test and deploy the Docker image | after both jobs pass | builds the image (`Dockerfile`), starts a container and runs the smoke test inside it with the U-Net loaded and the web page served (13 checks) |
| Deploy | push to `main` only, after the image test passes | publishes the tested image to GitHub Container Registry as `ghcr.io/muhammadhasan-04/resq-flood:latest` and `:<commit>` |

A failing job stops the later ones, so an image is only published when every test passed. Each member's commits run
the same pipeline, and the commit history shows who changed what.

## The smoke test

`scripts/ci_smoke_test.py` needs no data folder. It writes two synthetic Sentinel-1 GeoTIFFs (a flooded scene and a dry
scene near Dadu), uploads them the way the web page does, and checks: health, place list, FLOOD DETECTED on the flood
scene with a plausible area, NO FLOOD DETECTED on the dry scene, the PDF and GeoTIFF downloads, refusal of a non-image
file, 404 for unknown results and jobs, the web page (container only) and that the service is still healthy.

Measured before publishing the pipeline (4 Dec 2026): 11/11 in a clean Python 3.12 environment without PyTorch, as on
the runner; 13/13 with model M2 on CPU, no data folder and no internet, as in the container (12 s).

## Checks that stay on the project laptop

They need the training data, the demo pack and the GPU, which are not in the repository:

```bash
python scripts/full_verification.py --model runs/M2/best_model.json   # 99 checks
python scripts/edge_case_test.py                                      # 100 edge and failure cases
python scripts/acceptance_test.py                                     # 19 demo scenes
python scripts/web_api_test.py                                        # 53 web checks (service running)
```

## Running the deployed image

```bash
docker run -p 8000:8000 ghcr.io/muhammadhasan-04/resq-flood:latest      # then open http://localhost:8000
docker compose up                                                       # same, with a cache volume
```

The image holds the detection service, model M2 (CPU), the VV-only model and the web page. Uploads, detection, the
map view and the downloads work in it. JRC water tiles and live satellite passes are downloaded when the container has
internet. Relief routing needs the OpenStreetMap extract for Pakistan (368 MB), which is not in the image; the routing
button then reports that the road data is missing.

## Notes

- The model files go into git as normal files (each `best.pt` is under GitHub's 100 MB limit); `last.pt`, caches and
  the poster PSD stay out (`.gitignore`). Shell scripts keep Unix line endings on every machine (`.gitattributes`).
- The first published image may be private on GitHub. To let anyone pull it: GitHub, your profile, Packages,
  resq-flood, Package settings, Change visibility, Public.
- `frontend/` is the React web page and the routing engine (`frontend/backend/`), the same files as the prototype
  folder. The local app keeps serving `../resqflood-prototype/dist` and using `../resqflood-prototype/backend`, so
  nothing changes for `bash scripts/start_web_app.sh`.
