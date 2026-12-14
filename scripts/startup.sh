#!/bin/bash -e
source /opt/gow/bash-lib/utils.sh
for file in /opt/gow/startup.d/*; do
  if [[ -f $file ]]; then source "$file"; fi
done
source /opt/gow/launch-comp.sh
if [[ ${TRIGGERS_X11:-0} == 1 ]]; then
  export DISPLAY=:92
  Xwayland "$DISPLAY" -fullscreen -geometry "${GAMESCOPE_WIDTH:-1920}x${GAMESCOPE_HEIGHT:-1080}" -nolisten tcp &
  xpid=$!
  unset WAYLAND_DISPLAY WAYLAND_SOCKET
  export XDG_SESSION_TYPE=x11 GDK_BACKEND=x11
  for i in {1..100}; do
    kill -0 "$xpid" || exit 1
    xprop -root >/dev/null 2>&1 && break
    sleep .1
  done
  xprop -root >/dev/null
  openbox &
  exec /opt/triggers/bootstrap.sh
fi
launcher /opt/triggers/bootstrap.sh
