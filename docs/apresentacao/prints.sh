#!/usr/bin/env bash
# Gera _prints/slide-NN.png (1920x1080, estado final via ?snap) de cada slide do deck.
# Uso: bash prints.sh deck.html   (rodar na pasta do deck)
# Requer o Chrome headless do cache do Playwright (~/Library/Caches/ms-playwright).
set -euo pipefail
DECK="${1:?uso: bash prints.sh <deck.html>}"
DIR="$(pwd)"
H="$(find ~/Library/Caches/ms-playwright -name chrome-headless-shell -type f 2>/dev/null | sort | tail -1)"
[ -x "$H" ] || { echo "chrome-headless-shell não encontrado (npx playwright install chromium-headless-shell)" >&2; exit 1; }
N="$(grep '<section class="slide' "$DIR/$DECK" | grep -vc 'data-hidden' || true)"
mkdir -p "$DIR/_prints" && rm -f "$DIR/_prints/"slide-*.png
for n in $(seq 1 "$N"); do
  "$H" --headless --hide-scrollbars --window-size=1920,1080 --virtual-time-budget=3000 \
    --screenshot="$DIR/_prints/slide-$(printf %02d "$n").png" \
    "file://$DIR/$DECK?snap#$n" >/dev/null 2>&1
done
echo "ok: $N prints em $DIR/_prints"
