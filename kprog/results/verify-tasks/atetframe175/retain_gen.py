import runpy,sys,shutil,pathlib
original=shutil.rmtree
def retain(path,*a,**kw):
    if pathlib.Path(path).name.endswith("post-BZEDvA") and pathlib.Path(path).exists(): return
    return original(path,*a,**kw)
shutil.rmtree=retain
script=sys.argv.pop(1)
runpy.run_path(script,run_name="__main__")
