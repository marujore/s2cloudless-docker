import argparse
import sys
import os
from pathlib import Path

import numpy as np
import rasterio
from rasterio.warp import reproject, Resampling
from s2cloudless import S2PixelCloudDetector

S2_BANDS = [
    "B01", "B02", "B04", "B05", "B08",
    "B8A", "B09", "B10", "B11", "B12"
]

def find_band_files(safe_path: Path) -> dict:
    jp2_files = list(safe_path.rglob("IMG_DATA/*.jp2"))
    band_paths = {}

    for jp2 in jp2_files:
        for band in S2_BANDS:
            if f"_{band}." in jp2.name:
                band_paths[band] = jp2

    missing = set(S2_BANDS) - set(band_paths)
    if missing:
        raise RuntimeError(f"Missing required bands: {sorted(missing)}")

    return band_paths

def apply_offset(data, offset = -1000):
    return data.astype(np.int16) + offset

def scale_10k(data):
    return data.astype(np.float32)/10000


def run_s2cloudless(safe_dir: Path, output_dir: Path):
    safe = find_band_files(safe_dir)
    item_name = safe_dir.name.replace('.SAFE','')

    with rasterio.open(safe["B01"]) as src:
        B01=src.read()
        B01 = scale_10k(apply_offset(B01))
        tmparr = np.empty_like(B01)
        aff = src.transform
        crs = src.crs
        profile = src.profile.copy()
        print(B01.shape)

    def reproj(band):
        reproject(
            band, tmparr,
            src_transform=src.transform,
            dst_transform=aff,
            src_crs=src.crs,
            dst_crs=crs,
            resampling=Resampling.bilinear
        )
        return tmparr.copy()

    with rasterio.open(safe["B02"]) as src:
        B02 = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B04"]) as src:
        B04 = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B05"]) as src:
        B05 = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B08"]) as src:
        B08 = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B8A"]) as src:
        B8A = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B11"]) as src:
        B11 = reproj(scale_10k(apply_offset(src.read())))
    with rasterio.open(safe["B12"]) as src:
        B12 = reproj(scale_10k(apply_offset(src.read())))

    with rasterio.open(safe["B09"]) as src:
        B09 = scale_10k(apply_offset(src.read()))
    with rasterio.open(safe["B10"]) as src:
        B10 = scale_10k(apply_offset(src.read()))

    bands = np.array([np.dstack((B01[0],B02[0],B04[0],B05[0],B08[0],B8A[0],B09[0],B10[0],B11[0],B12[0]))])

    cloud_detector = S2PixelCloudDetector(threshold=0.4, average_over=4, dilation_size=2)

    cloud_probs = cloud_detector.get_cloud_probability_maps(bands)
    mask = cloud_detector.get_cloud_masks(bands).astype(rasterio.uint8)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Mask
    out_profile = profile.copy()
    out_profile.update(
        driver="GTiff",
        height=mask.shape[1],
        width=mask.shape[2],
        count=1,
        dtype=rasterio.uint8,
        compress="lzw"
    )

    output_item_dir = output_dir / item_name
    output_item_dir.mkdir(parents=True, exist_ok=True)

    with rasterio.open(output_item_dir / f"{item_name}_s2cloudless_cloudmask.tif", "w", **out_profile) as dst:
        dst.write(mask)

    # Probability
    out_profile.update(dtype=cloud_probs.dtype)

    with rasterio.open(output_item_dir / f"{item_name}_s2cloudless_cloudprob.tif", "w", **out_profile) as dst:
        dst.write(cloud_probs)

def main():
    parser = argparse.ArgumentParser(
        description="Run s2cloudless over a Sentinel-2 SAFE directory"
    )

    parser.add_argument(
        "-i", "--input",
        required=True,
        help="Path to Sentinel-2 SAFE directory"
    )

    parser.add_argument(
        "-o", "--output",
        required=True,
        help="Directory to store outputs"
    )

    args = parser.parse_args()

    safe_dir = Path(args.input)
    output_dir = Path(args.output)

    if not safe_dir.exists():
        print(f"❌ Input directory does not exist: {safe_dir}", file=sys.stderr)
        sys.exit(1)

    run_s2cloudless(safe_dir, output_dir)

if __name__ == "__main__":
    main()