#!/usr/bin/env bash
# Start the ResQFlood web app (detection service + the built web pages) inside WSL.
#   bash scripts/start_web_app.sh            # then open http://localhost:8000
#   PORT=8010 bash scripts/start_web_app.sh
# Needs the torch environment (~/resq-venv). The web pages are served from ../resqflood-prototype/dist;
# rebuild them with "npm run build" in that folder after changing the React code.
set -e
cd "$(dirname "$0")/.."
source ~/resq-venv/bin/activate
python - <<'PY'
import torch
print("torch", torch.__version__, "| GPU available:", torch.cuda.is_available())
PY
exec uvicorn resqflood.api.detect_api:app --host 0.0.0.0 --port "${PORT:-8000}"
