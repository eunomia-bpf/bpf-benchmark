import pickle,subprocess,os,collections,multiprocessing,json
os.chdir('/workspaces/repository')
rows=pickle.load(open('/tmp/chg.pkl','rb'))
files=sorted({f for r in rows for f in r['allfiles']})
head=set(subprocess.check_output(['git','ls-files'],text=True).splitlines())
live=[f for f in files if f in head]
def bl(f):
    try:o=subprocess.check_output(['git','blame','-w','-M','--line-porcelain','HEAD','--',f],text=True,errors='replace',timeout=900,stderr=subprocess.DEVNULL)
    except Exception as e:return f,None
    c=collections.Counter()
    for l in o.splitlines():
        if len(l)>41 and l[40]==' ' and all(ch in '0123456789abcdef' for ch in l[:40]):
            c[l[:40]]+=1
    return f,c
if __name__=='__main__':
    with multiprocessing.Pool(6) as p:
        res=dict(p.imap_unordered(bl,live,chunksize=4))
    surv=collections.defaultdict(dict)
    for f,c in res.items():
        if c is None:continue
        for h,n in c.items():surv[h][f]=n
    pickle.dump((surv,[f for f in files if f not in head],[f for f,c in res.items() if c is None]),open('/tmp/blame.pkl','wb'))
    print(len(live),len(files))
