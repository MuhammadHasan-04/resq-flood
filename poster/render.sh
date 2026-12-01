#!/usr/bin/env bash
# Render ResQFlood posters with headless Chrome (run from Git Bash; final mode also needs WSL with the resq venv).
#   ./render.sh preview            -> out/preview/<name>.png   (1080 x 1656, quick check)
#   ./render.sh final              -> out/<name>.jpg (6480 x 9936, 288 dpi) + out/<name>.pdf (22.5 x 34.5 in)
#   ./render.sh final poster3_*    -> only the matching posters
# Final mode draws the poster in 6 horizontal strips (a single 64-megapixel screenshot is too big
# for Chrome to paint reliably) and stitch.py joins them.
set -e
cd "$(dirname "$0")"
CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
MODE="${1:-preview}"; PAT="${2:-poster*}"
WIN="$(pwd -W)"; BANDS=6; BH=552
mkdir -p out/preview out/.bands
for f in $PAT.html; do
  n="${f%.html}"; url="file:///$WIN/$f"
  common=(--headless=new --hide-scrollbars --virtual-time-budget=15000 --run-all-compositor-stages-before-draw --no-first-run --user-data-dir="$WIN/out/.chrome")
  if [ "$MODE" = preview ]; then
    "$CHROME" "${common[@]}" --window-size=2160,3312 --force-device-scale-factor=0.5 --screenshot="$WIN/out/preview/$n.png" "$url" >/dev/null 2>&1
  else
    for b in $(seq 0 $((BANDS-1))); do
      "$CHROME" "${common[@]}" --window-size=2160,$BH --force-device-scale-factor=3 --screenshot="$WIN/out/.bands/${n}_$b.png" "$url?band=${b}of$BANDS" >/dev/null 2>&1
    done
    wsl -e bash -lc "source ~/resq-venv/bin/activate && cd '$(wslpath -a . 2>/dev/null || pwd | sed 's#^/c/#/mnt/c/#')' && python stitch.py $n $BANDS"
  fi
  echo "rendered $n ($MODE)"
done
rm -rf out/.chrome out/.bands
