import runpy, shutil, sys
from pathlib import Path
original = shutil.rmtree
def keep_generated(path, *args, **kwargs):
    if (Path(path) / "generated").exists():
        return
    return original(path, *args, **kwargs)
shutil.rmtree = keep_generated
sys.argv = ["kprog/verify/gen.py", "/workspaces/kprog-raw/atetframe360/requests.tsv", "/workspaces/kprog-raw/atetframe360/gen", "/var/tmp/kprog-tmp/atetframe360/gen", "1"]
runpy.run_path("kprog/verify/gen.py", run_name="__main__")
