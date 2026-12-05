#!/opt/homebrew/bin/bash
# ROO-2: saving the product form undoes stock taken by orders paid while the form was open.
set -u
source "$(dirname "$0")/lib.sh"
fresh
O=$W/owner.jar S=$W/shopper.jar
say "owner signs in and opens /admin/products/4 (Assam Mokalbari); the values the form shows:"
signin $O
form_open $O 4 $W/form4.txt
cat $W/form4.txt
say "another browser buys 2 x Assam 100 g and clicks Zaplatit"
add $S 4 100
setqty $S 4 100 2
basket $S
PAY=$(checkout $S); echo "checkout -> $PAY"
pay $S "$PAY"
say "/admin in a new tab: Assam row"
admin_row $O 4
say "first tab: change only the short text and click Ulozit (the browser posts every field as the form showed it)"
form_save $O 4 $W/form4.txt 'description=Plny a sladovy indicky caj. Novy text.'
say "/admin again: Assam row"
admin_row $O 4
sqlite3 "$W/a.sqlite" "SELECT 'paid orders:', count(*) FROM orders WHERE status='paid'; SELECT 'Assam 100 g stock:', stock FROM product_sizes WHERE product_id=4 AND grams=100;"

say "SAME FOR A TEAPOT: fresh store; owner opens /admin/products/12 (Litinova konvice 0,8 l); a shopper buys 1; owner saves"
fresh
O=$W/owner.jar S=$W/shopper.jar
signin $O
form_open $O 12 $W/form12.txt
grep '^stock=' $W/form12.txt
add $S 12
PAY=$(checkout $S); echo "checkout -> $PAY"
pay $S "$PAY"
admin_row $O 12
form_save $O 12 $W/form12.txt 'description=Novy text.'
admin_row $O 12
stop_server
