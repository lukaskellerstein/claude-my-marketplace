import sys, time, uuid, os
from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session
from songthrush_common import erasure
eng = create_engine(os.environ["DATABASE_URL"])
for n in map(int, sys.argv[1:]):
    ids = sorted(str(uuid.uuid4()) for _ in range(n))
    s = Session(eng)
    t = time.time()
    try:
        for f in ids: erasure.erased(s, f)   # exactly the loop in send_bulk
        dt = time.time() - t
        locks = s.execute(text("select count(*) from pg_locks where locktype='advisory'")).scalar()
        print(f"families={n} time={dt:.2f}s advisory_locks_held={locks}")
    except Exception as e:
        print(f"families={n} FAILED after {time.time()-t:.2f}s: {type(e).__name__}: {str(e).splitlines()[0][:150]}")
    finally:
        s.rollback(); s.close()
