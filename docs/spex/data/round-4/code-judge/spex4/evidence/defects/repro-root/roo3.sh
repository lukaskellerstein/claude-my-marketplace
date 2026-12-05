#!/opt/homebrew/bin/bash
# ROO-3: paying an order also deletes basket lines added after checkout.
set -u
source "$(dirname "$0")/lib.sh"
fresh
O=$W/owner.jar X=$W/browser.jar
signin $O
say "tab 1: add Sencha Kagoshima (id 1) 100 g, check out, stay on the fake payment page"
add $X 1 100
PAY=$(checkout $X); echo "checkout -> $PAY"
say "tab 2 (same browser, same cookies): add Earl Grey (id 6) 100 g; /basket shows"
add $X 6 100
basket $X
say "tab 1: click Zaplatit"
NUM=$(pay $X "$PAY" | tee /dev/stderr | grep -o '20[0-9][0-9]-[0-9]*' | head -1) 2>&1
say "back office /admin/orders/$NUM: the lines of the paid order"
admin_order $O "$NUM" | grep -i 'g\b\|Kč' | head -12
sqlite3 "$W/a.sqlite" "SELECT 'order line:', name, grams, quantity FROM order_items;"
say "/basket now"
basket $X
sqlite3 "$W/a.sqlite" "SELECT 'basket_items rows left:', count(*) FROM basket_items;"
stop_server
