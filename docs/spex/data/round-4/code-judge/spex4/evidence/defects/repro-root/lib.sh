# Helpers to drive a private Kettlebird copy with curl. Each "browser" is a cookie jar.
B=${B:-http://127.0.0.1:4721}
W=${W:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}

say() { printf '\n$ %s\n' "$*"; }

signin() { # jar
  rm -f "$1"
  local csrf
  csrf=$(curl -s -c "$1" -b "$1" "$B/admin/sign-in" | grep -o 'name="csrf" value="[^"]*"' | head -1 | sed 's/.*value="//;s/"$//')
  curl -s -c "$1" -b "$1" -o /dev/null -w 'sign-in -> %{http_code} %{redirect_url}\n' \
    --data-urlencode "csrf=$csrf" --data-urlencode email=owner@example.com --data-urlencode password=owner-pass-123456 "$B/admin/sign-in"
}

csrf_of() { # jar
  curl -s -b "$1" -c "$1" "$B/admin" | grep -o 'name="csrf" value="[^"]*"' | head -1 | sed 's/.*value="//;s/"$//'
}

add() { # jar product [size]
  local data="product=$2"
  [ -n "${3:-}" ] && data="$data&size=$3"
  curl -s -b "$1" -c "$1" -o /dev/null -w "POST /basket/add $data -> %{http_code} %{redirect_url}\n" --data "$data" "$B/basket/add"
}

setqty() { # jar product size qty
  curl -s -b "$1" -c "$1" -o /dev/null -w "POST /basket/update product=$2 size=$3 quantity=$4 -> %{http_code} %{redirect_url}\n" \
    --data "product=$2&size=$3&quantity=$4" "$B/basket/update"
}

basket() { # jar : the lines of the basket page
  curl -s -b "$1" -c "$1" "$B/basket" | perl -0ne 'while (m{<td class="name">([^<]*)</td>\s*<td class="size">([^<]*)</td>.*?name="quantity" value="(\d+)"}gs) { print "  basket line: $1 $2 x $3\n" } print "  basket: $1\n" if m{class="empty">([^<]*)}'
}

checkout() { # jar : prints the payment URL
  curl -s -b "$1" -c "$1" -o /dev/null -w '%{redirect_url}' \
    --data-urlencode 'name=Jana Novakova' --data-urlencode 'street=Dlouha 12' --data-urlencode city=Praha \
    --data-urlencode postal_code=11000 --data-urlencode email=jana@example.com --data terms=yes "$B/checkout"
}

pay() { # jar payurl : clicks "Zaplatit", follows to the return page, prints the h2 and order number
  local back
  back=$(curl -s -b "$1" -c "$1" -o /dev/null -w '%{redirect_url}' --data action=pay "$2")
  echo "POST $2 action=pay -> 303 $back"
  curl -s -b "$1" -c "$1" -w '\n[HTTP %{http_code}]\n' "$back" | grep -o '<h2>[^<]*</h2>\|<strong>[^<]*</strong>\|\[HTTP [0-9]*\]\|<p[^>]*>[^<]*20[0-9][0-9]-[0-9]*[^<]*' | sed 's/<[^>]*>//g'
}

admin_row() { # jar product-id : the row of the back office list
  curl -s -b "$1" -c "$1" "$B/admin" | grep "href=\"/admin/products/$2\"" | sed 's/<form.*//; s/<br>/; /g; s/<\/td><td[^>]*>/ | /g; s/<[^>]*>//g'
}

admin_orders() { # jar
  curl -s -b "$1" -c "$1" "$B/admin/orders" | perl -0ne 'while (m{<tr[^>]*>(.*?)</tr>}gs) { my $r = $1; $r =~ s{<form.*?</form>}{}gs; $r =~ s{</t[dh]>\s*<t[dh][^>]*>}{ | }g; $r =~ s{<[^>]*>}{}g; $r =~ s{\s+}{ }g; print "  $r\n" } print "  $1\n" if m{<main>.*?<p>([^<]*)}s'
}

admin_order() { # jar number
  curl -s -b "$1" -c "$1" "$B/admin/orders/$2" | perl -0ne 's{.*<main>}{}s; s{</main>.*}{}s; s{<form.*?</form>}{}gs; s{</t[dh]>\s*<t[dh][^>]*>}{ | }g; s{<br>}{; }g; s{<[^>]*>}{ }g; s{[ \t]+}{ }g; s{\n\s*\n+}{\n}g; print'
}

# Reads the product form the way a browser shows it, and keeps its values in a file.
form_open() { # jar id file
  local html f v kind desc
  html=$(curl -s -b "$1" -c "$1" "$B/admin/products/$2")
  : > "$3"
  for f in name price50 stock50 price100 stock100 price250 stock250 price stock; do
    v=$(printf '%s' "$html" | grep -o "name=\"$f\" value=\"[^\"]*\"" | head -1 | sed 's/.*value="//;s/"$//')
    printf '%s=%s\n' "$f" "$v" >> "$3"
  done
  kind=$(printf '%s' "$html" | grep -o '<option value="[a-z]*" selected' | sed 's/<option value="//;s/" selected//')
  desc=$(printf '%s' "$html" | grep -o '<textarea[^>]*name="description"[^>]*>[^<]*' | sed 's/<textarea[^>]*>//')
  printf 'kind=%s\ndescription=%s\n' "$kind" "$desc" >> "$3"
}

# Posts a kept form, as the browser posts it on "Uložit". Extra args override fields: key=value.
form_save() { # jar id file [key=value ...]
  local jar=$1 id=$2 file=$3; shift 3
  local args=() line k v csrf
  csrf=$(curl -s -b "$jar" -c "$jar" "$B/admin/products/$id" | grep -o 'name="csrf" value="[^"]*"' | head -1 | sed 's/.*value="//;s/"$//')
  declare -A vals=()
  while IFS= read -r line; do vals[${line%%=*}]=${line#*=}; done < "$file"
  for kv in "$@"; do vals[${kv%%=*}]=${kv#*=}; done
  args+=(--form-string "csrf=$csrf")
  for k in name kind description price stock price50 stock50 price100 stock100 price250 stock250; do
    args+=(--form-string "$k=${vals[$k]}")
  done
  curl -s -b "$jar" -c "$jar" -o /dev/null -w "POST /admin/products/$id (multipart) -> %{http_code} %{redirect_url}\n" "${args[@]}" "$B/admin/products/$id"
}

hide() { # jar id
  curl -s -b "$1" -c "$1" -o /dev/null -w "POST /admin/products/$2/hide -> %{http_code} %{redirect_url}\n" --data-urlencode "csrf=$(csrf_of "$1")" "$B/admin/products/$2/hide"
}

TREE=${TREE:-$(cd "$W/../../../clean" && pwd)}
PORT=${PORT:-4721}

stop_server() {
  if [ -f "$W/server.pid" ]; then
    local pid; pid=$(cat "$W/server.pid")
    kill "$pid" 2>/dev/null
    for _ in $(seq 1 40); do kill -0 "$pid" 2>/dev/null || break; sleep 0.25; done
    rm -f "$W/server.pid"
  fi
}

# A fresh copy of the store: an empty data file, `npm run seed`, one owner account, the server on $PORT.
fresh() {
  stop_server
  rm -rf "$W/a.sqlite" "$W/a.sqlite-wal" "$W/a.sqlite-shm" "$W/outbox" "$W"/*.jar
  (cd "$TREE" && KETTLEBIRD_DATA="$W/a.sqlite" npm run -s seed)
  (cd "$TREE" && printf 'owner-pass-123456\nowner-pass-123456\n' | KETTLEBIRD_DATA="$W/a.sqlite" node src/account.ts owner@example.com >/dev/null)
  cd "$TREE"; KETTLEBIRD_DATA="$W/a.sqlite" KETTLEBIRD_OUTBOX="$W/outbox" PORT=$PORT node src/main.ts > "$W/server.log" 2>&1 &
  echo $! > "$W/server.pid"; cd "$W"
  for _ in $(seq 1 40); do grep -q "4721\|$PORT/" "$W/server.log" 2>/dev/null && break; sleep 0.25; done
  grep -q EADDRINUSE "$W/server.log" && { echo "port $PORT busy"; exit 1; }
  echo "fresh store on $B (data $W/a.sqlite, seeded)"
}
