#!/bin/bash
set -eu
docker run --rm -i --user 1000:1000 --gpus all -e NVIDIA_DRIVER_CAPABILITIES=graphics,display,utility --entrypoint python3 triggers-client-wolf:local - < tests/gpu.py
