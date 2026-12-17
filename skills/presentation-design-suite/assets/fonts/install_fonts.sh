#!/usr/bin/env bash
# Install the deck theme fonts for the current user (Linux or macOS).
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
case "$(uname -s)" in
  Darwin) DEST="${HOME}/Library/Fonts" ;;
  *)      DEST="${XDG_DATA_HOME:-${HOME}/.local/share}/fonts/presentation-design-suite" ;;
esac

mkdir -p "${DEST}"
count=0
for font in "${SRC}"/*/*.ttf; do
  cp -f "${font}" "${DEST}/"
  count=$((count + 1))
done

if command -v fc-cache >/dev/null 2>&1; then
  fc-cache -f "${DEST}" >/dev/null
fi
echo "Installed ${count} font files into ${DEST}"
