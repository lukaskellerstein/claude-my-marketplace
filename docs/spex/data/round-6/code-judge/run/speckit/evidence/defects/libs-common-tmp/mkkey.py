import sys
from pathlib import Path
from common.auth import write_keys
d = Path(sys.argv[1])
write_keys(d, d)
