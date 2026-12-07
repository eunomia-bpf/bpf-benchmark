import importlib.util, json, pathlib, shutil, sys
root=pathlib.Path('/var/tmp/kprog-worktrees/kprog-xsweeprest8')
raw=pathlib.Path('/workspaces/kprog-raw/xsweeprest8')
spec=importlib.util.spec_from_file_location('generation',root/'kprog/verify/gen.py')
gen=importlib.util.module_from_spec(spec);spec.loader.exec_module(gen)
original=shutil.rmtree
def cleanup(path,*args,**kwargs):
    path=pathlib.Path(path)
    source=path/'generated'
    if source.exists():
        keep=pathlib.Path('/var/tmp/kprog-tmp/xsweeprest8/retained-intermediates');keep.mkdir(parents=True,exist_ok=True)
        for p in source.iterdir():
            if p.suffix in {'.mir','.bc','.c','.i'}: shutil.move(str(p),str(keep/p.name))
            elif p.suffix=='.json': shutil.copy2(p,raw/p.name)
    return original(path,*args,**kwargs)
gen.shutil.rmtree=cleanup
row=(raw/'request.tsv').read_text().strip().split('\t')
result=gen.one(row,raw/'gen',pathlib.Path('/var/tmp/kprog-tmp/xsweeprest8/generation'))
(raw/'generation-complete.json').write_text(json.dumps(result))
print(result,flush=True)
