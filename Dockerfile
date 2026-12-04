# ResQFlood web app in one image: detection service (FastAPI + model M2 on CPU) and the web page.
# Built and tested by .github/workflows/ci-cd.yml; published to ghcr.io on every push to main.
#   docker build -t resqflood .
#   docker run -p 8000:8000 resqflood            ->  http://localhost:8000

# ---- 1. web page (React, Vite) -------------------------------------------------------------------------------
FROM node:20-slim AS web
WORKDIR /web
COPY frontend/package.json frontend/.npmrc ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run typecheck && npm run build

# ---- 2. detection service --------------------------------------------------------------------------------------
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    RESQ_MODEL=/app/runs/M2/best_model.json \
    RESQ_DATA=/app/model_data \
    RESQ_JRC=/app/cache/jrc \
    RESQ_LIVE_DIR=/app/cache/live \
    RESQ_DEMO=/app/cache/demo \
    RESQ_FRONTEND_DIST=/app/frontend/dist
WORKDIR /app

# rasterio's wheel needs the XML library, which the slim base image leaves out
RUN apt-get update && apt-get install -y --no-install-recommends libexpat1 && rm -rf /var/lib/apt/lists/*

# CPU builds of the same library versions the model was trained and tested with
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch==2.11.0 torchvision==0.26.0
COPY requirements.txt ./
RUN pip install -r requirements.txt segmentation-models-pytorch==0.5.0 timm==1.0.30

COPY resqflood ./resqflood
COPY app ./app
COPY scripts ./scripts
COPY config ./config
# model M2, its tuned settings, the VV-only model and the normalisation statistics (same file as the training data's)
COPY runs/M2/best_model.json runs/M2/detector.json ./runs/M2/
COPY runs/M2_C6_r34_lee_plus_weak/best.pt ./runs/M2_C6_r34_lee_plus_weak/best.pt
COPY runs/M2_VV_single_pol/best.pt ./runs/M2_VV_single_pol/best.pt
COPY runs/M2_CHECKPOINT_20261120/norm_stats.json ./model_data/02_splits/norm_stats.json
COPY --from=web /web/dist ./frontend/dist

# run as a normal user; downloads (JRC tiles, satellite passes) and result files go to writable folders
RUN useradd --create-home resq \
 && mkdir -p /app/cache/jrc /app/cache/live /outputs \
 && chown -R resq /app/cache /outputs
USER resq
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health', timeout=8)"
CMD ["uvicorn", "resqflood.api.detect_api:app", "--host", "0.0.0.0", "--port", "8000"]
