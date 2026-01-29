ARG BASE_IMAGE=python:3.10-slim
FROM ${BASE_IMAGE}
LABEL maintainer="Rennan Marujo <rennan.marujo@inpe.br>"

USER root

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1

# ============================================================
# Dependências do sistema e utilitários geo
# ============================================================
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    gdal-bin \
    libgdal-dev \
    libproj-dev \
    proj-bin \
    libtiff-dev \
    libgeotiff-dev \
    && rm -rf /var/lib/apt/lists/*

RUN GDAL_VERSION="$(gdal-config --version)" \
    && pip install --upgrade pip setuptools wheel \
    && pip install "GDAL==${GDAL_VERSION}"

RUN pip install --no-cache-dir \
        patchify \
        rasterio \
        s2cloudless

# run s2cloudless
WORKDIR /app

COPY run_s2cloudless.py /app/

ENTRYPOINT ["python", "/app/run_s2cloudless.py"]