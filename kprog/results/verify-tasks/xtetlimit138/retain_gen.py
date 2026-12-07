import runpy,sys,shutil,pathlib
original=shutil.rmtree
counts={}
def retain(path,*a,**kw):
    p=pathlib.Path(path)
    if p.name.endswith('post-13aOPX'):
        counts[str(p)]=counts.get(str(p),0)+1
        if counts[str(p)] % 2 == 0: return
    return original(path,*a,**kw)
shutil.rmtree=retain
script=sys.argv.pop(1)
runpy.run_path(script,run_name='__main__')
