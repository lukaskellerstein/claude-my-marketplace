#!/bin/sh
# Own copy: the tree's nginx.conf.template, a stub backend, an ingress proxy in front, two clients.
set -e
H=$(cd "$(dirname "$0")" && pwd); T=$H/../../../clean/gateway/nginx.conf.template; N=cj-repro-roo6; I=nginx:1.28-alpine
clean() { docker rm -f $N-stub $N-gw $N-ing $N-a $N-b >/dev/null 2>&1 || true; docker network rm $N >/dev/null 2>&1 || true; }
trap clean EXIT; clean
docker network create $N >/dev/null
docker run -d --name $N-stub --network $N --network-alias stub -v "$H/stub.conf:/etc/nginx/conf.d/default.conf:ro" $I >/dev/null
docker run -d --name $N-gw --network $N --network-alias gateway -e NGINX_ENTRYPOINT_LOCAL_RESOLVERS=1 \
  -e IDENTITY_UPSTREAM=stub:8000 -e SCHOOL_UPSTREAM=stub:8000 -e BILLING_UPSTREAM=stub:8000 -e MESSAGES_UPSTREAM=stub:8000 \
  -v "$T:/etc/nginx/templates/default.conf.template:ro" $I >/dev/null
sleep 2
docker run -d --name $N-ing --network $N --network-alias ingress -v "$H/ingress.conf:/etc/nginx/conf.d/default.conf:ro" $I >/dev/null
docker run -d --name $N-a --network $N $I >/dev/null
docker run -d --name $N-b --network $N $I >/dev/null
sleep 2
for c in a b ing; do echo "$c: $(docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' $N-$c)"; done
echo "client A: 100 sign-in requests (status counts)"
docker exec $N-a sh -c 'for i in $(seq 100); do curl -s -o /dev/null -w "%{http_code}\n" -X POST http://ingress/api/identity/auth/login; done | sort | uniq -c'
echo "client B: first sign-in request, right after"
docker exec $N-b curl -s -o /dev/null -w "%{http_code}\n" -X POST http://ingress/api/identity/auth/login
echo "gateway log, last 2 lines:"; docker logs $N-gw 2>/dev/null | tail -2
