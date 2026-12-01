"""Per-program comparison of the replay image against master-f5b8771255."""
import csv,collections,sys,json
csv.field_size_limit(10**9)
def load(p):
    d=collections.defaultdict(list)
    for r in csv.DictReader(open(p),delimiter='\t',quoting=csv.QUOTE_NONE):d[(r['app'],r['name'])].append(r)
    return d
n=load('replay-504772546c/programs.tsv');o=load('master-f5b8771255/programs.tsv')
out={}
for app in ['tetragon','bcc','cilium']:
    ks=sorted(k for k in set(n)|set(o) if k[0]==app);rows=[]
    for k in ks:
        nn,oo=n.get(k,[]),o.get(k,[])
        rows.append(dict(name=k[1],old_emitted=len(oo),old_accepted=sum(r['failure_class']=='accepted' for r in oo),new_emitted=len(nn),new_accepted=sum(r['failure_class']=='accepted' for r in nn),
          old_first=[r['last_verifier_line'][:100] for r in oo if r['failure_class']!='accepted'][:1],new_first=[r['last_verifier_line'][:100] for r in nn if r['failure_class']!='accepted'][:1]))
    out[app]=rows
    print(app,'old acc',sum(r['old_accepted'] for r in rows),'/',sum(r['old_emitted'] for r in rows),'new acc',sum(r['new_accepted'] for r in rows),'/',sum(r['new_emitted'] for r in rows))
    print(' gained',[(r['name'],r['old_accepted'],r['new_accepted']) for r in rows if r['new_accepted']>r['old_accepted']])
    print(' lost',[(r['name'],r['old_accepted'],r['new_accepted'],r['new_first']) for r in rows if r['new_accepted']<r['old_accepted']])
    print(' only old',[r['name'] for r in rows if r['new_emitted']==0],' only new',[r['name'] for r in rows if r['old_emitted']==0])
json.dump(out,open('replay-504772546c/comparison.json','w'),indent=1)
