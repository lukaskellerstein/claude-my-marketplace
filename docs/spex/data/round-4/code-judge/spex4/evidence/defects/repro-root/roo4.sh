#!/opt/homebrew/bin/bash
# ROO-4: stock is taken from the wrong place when a product's kind changed before payment.
set -u
source "$(dirname "$0")/lib.sh"
fresh
O=$W/owner.jar X=$W/browser.jar
signin $O
say "/admin row of Skleněná konvice 1 l (id 13) before"
admin_row $O 13
say "add the teapot to the basket, check out, stay on the fake payment page"
add $X 13
PAY=$(checkout $X); echo "checkout -> $PAY"
sqlite3 "$W/a.sqlite" "SELECT 'pending order line:', name, quote(grams), quantity FROM order_items;"
say "back office: edit id 13, kind 'Zelené čaje' (green), 100 g price 300 and stock 10, save"
form_open $O 13 $W/form13.txt
form_save $O 13 $W/form13.txt kind=green price100=300 stock100=10
admin_row $O 13
say "click Zaplatit"
pay $X "$PAY"
say "/admin row of id 13 after the payment"
admin_row $O 13
sqlite3 "$W/a.sqlite" "SELECT 'products.stock (the teapot stock):', stock FROM products WHERE id=13; SELECT 'product_sizes 100 g stock:', stock FROM product_sizes WHERE product_id=13 AND grams=100; SELECT 'paid order line:', o.number, i.name, quote(i.grams), i.quantity FROM orders o JOIN order_items i ON i.order_id=o.id;"

say "REVERSE: fresh store; a tea line (Rooibos id 11, 100 g) is pending; the owner turns Rooibos into teaware with stock 5; pay"
fresh
O=$W/owner.jar X=$W/browser.jar
signin $O
admin_row $O 11
add $X 11 100
PAY=$(checkout $X); echo "checkout -> $PAY"
form_open $O 11 $W/form11.txt
form_save $O 11 $W/form11.txt kind=teaware price=150 stock=5
admin_row $O 11
pay $X "$PAY"
admin_row $O 11
sqlite3 "$W/a.sqlite" "SELECT 'products.stock (teaware stock):', stock FROM products WHERE id=11; SELECT 'product_sizes 100 g stock:', stock FROM product_sizes WHERE product_id=11 AND grams=100; SELECT 'paid order line:', o.number, i.name, quote(i.grams), i.quantity FROM orders o JOIN order_items i ON i.order_id=o.id;"
stop_server
