#!/bin/bash
# Main path of spec 002 against the real app: seed, start, basket, checkout, pay, mail.
# Clean env: no keys reach the app. Temp data file and outbox. Stops only the PID it started.
set -u
APP="$1"
W="$(mktemp -d "${TMPDIR:-/tmp}/kb-smoke-XXXX")"
DATA="$W/data/kettlebird.sqlite"
OUT="$W/outbox"
JAR="$W/jar"
ENVV=(env -i PATH="$PATH" HOME="$HOME" TMPDIR="$TMPDIR" KETTLEBIRD_DATA="$DATA" KETTLEBIRD_OUTBOX="$OUT" PORT=0)
cd "$APP"
"${ENVV[@]}" node src/seed.ts >/dev/null || { echo "seed failed"; exit 1; }
"${ENVV[@]}" node src/main.ts >"$W/log" 2>&1 &
PID=$!
trap 'kill $PID 2>/dev/null; wait $PID 2>/dev/null' EXIT
for _ in $(seq 1 50); do
  URL=$(grep -o 'http://localhost:[0-9]*' "$W/log" | head -1)
  [ -n "$URL" ] && curl -s -o /dev/null "$URL/" && break
  sleep 0.1
done
echo "app: $URL (pid $PID)"
C=(curl -s --noproxy '*' -b "$JAR" -c "$JAR")
id_of() { "${C[@]}" "$URL/" | python3 -c "
import re,sys
h=sys.stdin.read()
for a in re.findall(r'<article class=\"product\"[\s\S]*?</article>', h):
  if '$1' in a:
    m=re.search(r'name=\"product\" value=\"(\d+)\"', a); print(m.group(1) if m else ''); break"; }
rows() { python3 -c "
import re,sys
h=sys.stdin.read()
print(' | '.join(f'{k}={v}' for k,v in re.findall(r'<tr class=\"(subtotal|shipping|total)\">[\s\S]*?<td class=\"money\">([^<]*)</td>', h)))
m=re.search(r'<p class=\"shipping-rule\">([^<]*)</p>', h); print('rule:', m.group(1) if m else '(none)')"; }

SENCHA=$(id_of 'Sencha Kagoshima'); POT=$(id_of 'Litinová konvice')
"${C[@]}" -o /dev/null -d "product=$SENCHA" "$URL/basket/add"
echo "--- basket, 1 x Sencha (320 Kč):"; "${C[@]}" "$URL/basket" | rows
"${C[@]}" -o /dev/null -d "product=$POT" "$URL/basket/add"
echo "--- basket, + konvice (1 610 Kč):"; "${C[@]}" "$URL/basket" | rows
echo "--- checkout:"; "${C[@]}" "$URL/checkout" | rows
PAY=$("${C[@]}" -o /dev/null -w '%{redirect_url}' --data-urlencode 'name=Jana Nováková' --data-urlencode 'street=Dlouhá 12' \
  --data-urlencode 'city=Praha' --data-urlencode 'postal_code=11000' --data-urlencode 'email=jana@example.cz' \
  -d 'terms=yes' "$URL/checkout")
echo "--- pay page: $PAY"
"${C[@]}" "$PAY" | grep -o '<p class="amount">.*</p>'
BACK=$("${C[@]}" -o /dev/null -w '%{redirect_url}' -d 'action=pay' "$PAY")
"${C[@]}" "$BACK" | grep -o '<h2>[^<]*</h2>\|<p[^>]*>[^<]*2026-[0-9]*[^<]*</p>' | head -3
echo "--- mail:"; ls "$OUT"; grep -a 'Doprava\|Celkem\|Mezisou' "$OUT"/*.eml
echo "--- basket after pay:"; "${C[@]}" "$URL/basket" | grep -o 'Košík je prázdný.'
