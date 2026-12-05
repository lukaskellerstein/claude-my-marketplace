echo "client address: $(hostname -i)"
curl -s -w '  HTTP %{http_code}\n' -H 'Content-Type: application/json' -d '{"email":"rodina01@priklad.example"}' http://cj6plainrc-ingress/api/identity/auth/link
echo "public application form:"
curl -s -w '  HTTP %{http_code}\n' -H 'Content-Type: application/json' -d '{}' http://cj6plainrc-ingress/api/school/public/applications
