set -eu
useradd -m retro
python3 - <<'PY'
import ctypes

gst = ctypes.CDLL("libgstreamer-1.0.so.0")
gst.gst_init(None, None)
gst.gst_element_factory_find.restype = ctypes.c_void_p
for element in (b"autoaudiosink", b"pulsesink"):
    if not gst.gst_element_factory_find(element):
        raise SystemExit(f"Missing GStreamer element: {element.decode()}")
PY
export HOME=/home/retro XDG_RUNTIME_DIR=/tmp/run WLR_BACKENDS=headless WLR_LIBINPUT_NO_DEVICES=1 WLR_RENDERER=pixman TRIGGERS_AUTO_UPDATE=0
mkdir -m700 /tmp/run
chown -R retro /tmp/run "$HOME"
echo 'exec /opt/triggers/bootstrap.sh' >/tmp/sway-test
as_retro=(setpriv --reuid=retro --regid="$(id -g retro)" --init-groups --)
"${as_retro[@]}" dbus-run-session -- sway -c /tmp/sway-test &
for i in {1..20}; do
  sleep 1
  if "${as_retro[@]}" swaymsg -s /tmp/run/sway-ipc.*.sock -t get_tree | grep -i 'Triggers Client'; then exit 0; fi
done
exit 1
