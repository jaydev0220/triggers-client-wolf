#!/bin/bash
set -eu
for file in "$1/usr/bin/triggers-client" "$1/usr/lib/Triggers Client/gstreamer-1.0/libgsttauriasset.so"; do
  libs=$(LC_ALL=C ldd "$file")
  if grep 'not found' <<<"$libs"; then exit 1; fi
done
