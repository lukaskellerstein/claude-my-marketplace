#!/opt/homebrew/bin/bash
# ROO-1: a pending order is paid for a tin that is sold out (or a product that is hidden) by then.
set -u
source "$(dirname "$0")/lib.sh"
fresh
O=$W/owner.jar A=$W/browserA.jar Bj=$W/browserB.jar
say "owner signs in, sets Da Hong Pao (id 8) 100 g stock to 1"
signin $O
form_open $O 8 $W/form8.txt
form_save $O 8 $W/form8.txt stock100=1
admin_row $O 8
say "browser A: add Da Hong Pao 100 g, check out, stay on the fake payment page"
add $A 8 100
PAYA=$(checkout $A); echo "checkout -> $PAYA"
say "browser B: add Da Hong Pao 100 g, check out, click Zaplatit"
add $Bj 8 100
PAYB=$(checkout $Bj); echo "checkout -> $PAYB"
pay $Bj "$PAYB"
say "back office after B paid"
admin_row $O 8
say "browser A clicks Zaplatit"
pay $A "$PAYA"
say "back office /admin/orders after A paid"
admin_orders $O
say "back office /admin row of Da Hong Pao"
admin_row $O 8
say "data file: paid orders with a Da Hong Pao line, and the 100 g stock"
sqlite3 "$W/a.sqlite" "SELECT o.number, o.status, i.name, i.grams, i.quantity FROM orders o JOIN order_items i ON i.order_id = o.id WHERE i.product_id = 8; SELECT 'stock 100 g:', stock FROM product_sizes WHERE product_id = 8 AND grams = 100;"

say "VARIANT: hidden product. fresh store; browser C buys Tie Guan Yin (id 7) up to the payment page; owner clicks Skryt; C pays"
fresh
O=$W/owner.jar C=$W/browserC.jar
signin $O
add $C 7 100
PAYC=$(checkout $C); echo "checkout -> $PAYC"
hide $O 7
admin_row $O 7
echo "store page lists Tie Guan Yin: $(curl -s $B/ | grep -c 'Tie Guan Yin')"
pay $C "$PAYC"
admin_orders $O
sqlite3 "$W/a.sqlite" "SELECT o.number, o.status, i.name, p.hidden FROM orders o JOIN order_items i ON i.order_id = o.id JOIN products p ON p.id = i.product_id;"
stop_server
