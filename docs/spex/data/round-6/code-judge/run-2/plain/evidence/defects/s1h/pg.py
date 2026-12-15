import pgserver, time, sys
db = pgserver.get_server("/tmp/s1h-pgdata", cleanup_mode=None)
open("/tmp/s1h-uri","w").write(db.get_uri())
print(db.get_uri(), flush=True)
time.sleep(600)
