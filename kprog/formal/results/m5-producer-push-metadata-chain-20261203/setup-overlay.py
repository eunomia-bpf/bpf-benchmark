from pathlib import Path
import os,sys
old=Path('/var/tmp/kprog-tmp/formal64/lean');new=Path(sys.argv[1])
assert new.is_absolute() and not new.exists()
for base,dirs,files in os.walk(old):
    rel=Path(base).relative_to(old);(new/rel).mkdir(parents=True,exist_ok=True)
    for name in files:
        (new/rel/name).symlink_to((Path(base)/name).resolve())
# Before rebuilding a module, unlink its individual output symlink.
