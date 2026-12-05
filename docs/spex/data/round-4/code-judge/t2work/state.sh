#!/bin/bash
# Prints the state of the store at $1: product count on store page, sign-in result for both owners, admin order list.
B=$1; W=$2
for who in "jana@kettlebird.cz JanaHeslo-2026!" "petr@kettlebird.cz PetrHeslo-2026!"; do
  set -- $who; J=$W/state-$1.jar; rm -f $J
  CSRF=$(curl -s -c $J -b $J $B/admin/sign-in | grep -o 'name="csrf" value="[^"]*"' | sed 's/.*value="//;s/"//')
  code=$(curl -s -c $J -b $J -o /dev/null -w '%{http_code} %{redirect_url}' --data-urlencode "csrf=$CSRF" --data-urlencode "email=$1" --data-urlencode "password=$2" $B/admin/sign-in)
  echo "sign-in $1 -> $code"
done
J=$W/state-jana@kettlebird.cz.jar
echo "store page products: $(curl -s $B/ | grep -c '<article class="product">')"
echo "admin product rows (incl. header): $(curl -s -b $J $B/admin | grep -c "<tr")"
echo "admin orders:"; curl -s -b $J $B/admin/orders | sed -n '/<main>/,/<\/main>/p' | sed 's/<[^>]*>/ /g' | tr -s ' ' | grep -v '^\s*$'
