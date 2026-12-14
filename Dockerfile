FROM debian:bookworm-slim AS extractor
RUN apt-get update && apt-get install -y --no-install-recommends python3 openssl
COPY scripts/*.py scripts/
COPY config/latest.json config/
COPY Triggers.Client_4.10.2_amd64.deb /seed.deb
RUN echo 'a4f9dc01cecda710ea0e9e9d3c3b435ca95c091a6383d9922c9308da377b977f  /seed.deb' | sha256sum -c - && python3 scripts/seed.py /seed.deb /seed

FROM ghcr.io/games-on-whales/base-app:fedora@sha256:5720379cbb0bd503d53e2501b09b209fb2c5ced2bc3024b5a512f090dde47631
RUN mv /home/retro/.local/share/wget /var/cache/gow-wget && rmdir /home/retro/.local/share /home/retro/.local
# Replace gosu's embedded Go runtime and drop the unused Kitty terminal.
RUN dnf remove -y --no-autoremove kitty-kitten && \
    dnf upgrade -y --refresh --setopt=install_weak_deps=False --security && \
    dnf upgrade -y --setopt=install_weak_deps=False dnf5 dnf5-plugins libdnf5 libdnf5-cli && \
    dnf install -y --setopt=install_weak_deps=False webkit2gtk4.1 libayatana-appindicator-gtk3 openssl gnome-keyring libsecret /usr/bin/setpriv && \
    dnf clean all && \
    command -v setpriv && \
    sed -i 's/^exec gosu "${UNAME}" /exec setpriv --reuid="${UNAME}" --regid="$(id -g "$UNAME")" --init-groups -- /' /entrypoint.sh && \
    grep -q '^exec setpriv ' /entrypoint.sh && rm /usr/bin/gosu
# WebKitGTK needs autoaudiosink and a PulseAudio sink on the login page.
RUN dnf install -y --setopt=install_weak_deps=False gstreamer1-plugins-good openbox && dnf clean all
COPY --from=extractor /seed /opt/seed
COPY scripts /opt/triggers
COPY --chmod=755 scripts/startup.sh /opt/gow/startup-app.sh
ENV XDG_RUNTIME_DIR=/tmp/.X11-unix
RUN bash /opt/triggers/dependencies.sh /opt/seed
