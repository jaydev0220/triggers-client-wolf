#!/bin/bash
set -euo pipefail
home=$(mktemp -d)
trap 'rm -rf "$home"' EXIT
for pass in first second; do
  docker run -i --rm --network none -u "$(id -u):$(id -g)" -v "$home:/home/retro" -e HOME=/home/retro -e TRIGGERS_AUTO_UPDATE=0 -e PASS="$pass" --entrypoint python3 triggers-client-wolf:local - <<'PY'
import sys, os
sys.path.insert(0,"/opt/triggers")
import runtime as r
marker=r.Path.home()/".minecraft/save"
if os.environ["PASS"]=="first":
    marker.parent.mkdir()
    marker.write_text("saved")
else:
    assert marker.read_text()=="saved" and (r.Path.home()/".local/share/triggers-runtime/current").is_dir()
r.launch=lambda folder:(0,20)
assert r.main()==0
PY
done
