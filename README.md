# s2cloudless-docker

S2cloudless docker.

## Dependencies

- Docker

## Installation

1. Run

Build the image:
   ```bash
   $ docker build -t bdc/s2cloudless:1.7.3 .
   ```

## Usage

To process a Sentinel-2 scene (e.g. `S2A_MSIL1C_20250104T125311_N0511_R052_T24MYT_20250104T143016.SAFE`) run

```bash
$ docker run --rm \
    -v /path/to/input/:/mnt/input:rw \
    -v /path/to/output:/mnt/output:rw \
    bdc/s2cloudless:1.7.3 \
    -i /mnt/input/path/to/S2A_MSIL1C_20250104T125311_N0511_R052_T24MYT_20250104T143016.SAFE
    -o /mnt/output
```

Example
```bash
docker run --rm \
  -v /tower/ImgRepo/Sentinel-2/L1C:/mnt/input:rw \
  -v /tower/Tasks/s2cloudless/output:/mnt/output:rw \
  bdc/s2cloudless:1.7.3 \
  -i /mnt/input/S2C_MSIL1C_20251210T125311_N0511_R052_T24LZQ_20251210T131522.SAFE \
  -o /mnt/output
```
Results are written on mounted `/mnt/output`.

## Acknowledgements

Copyright from s2cloudless code are held by [Sentinel-Hub](https://github.com/sentinel-hub/sentinel2-cloud-detector).
