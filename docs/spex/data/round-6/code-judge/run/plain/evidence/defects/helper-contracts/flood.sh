echo "client address: $(hostname -i)"
curl -s -o /dev/null -w '%{http_code}\n' -H 'Content-Type: application/json' -d '{}' "http://cj6plainrc-ingress/api/identity/auth/link?n=[1-45]" | sort | uniq -c
