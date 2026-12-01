"""Group the refused (b_stock_passed false) verdicts of one app in a collected directory by verifier error line.
usage: classify-refusals.py <collected dir> <app> <out.md>"""
import gzip,json,re,sys
from collections import defaultdict
d,app,out=sys.argv[1:4]
progs=[v for v in json.load(gzip.open(d+'/verdicts.json.gz','rt')) if v['app']==app]
def parts(v):
    lines=[l for l in v.get('verification_error','').split('\n') if l.strip()]
    first=lines[0] if lines else ''
    tail=[l for l in lines if not re.match(r'^(verification time |stack depth |processed \d+ insns|Looks like)',l)]
    err=tail[-1] if tail else 'missing verification error'
    insn=next((l for l in reversed(tail[:-1]) if re.match(r'^\d+: \(',l)),'')
    insn=re.sub(r'\s{2,};.*$','',insn)
    return first,err,insn
groups=defaultdict(list)
for v in progs:
    if v.get('b_stock_passed'):continue
    first,err,insn=parts(v)
    key=v['failure_class']
    e=v.get('verification_error','')
    if 'Traceback' in e:
        pre=e.split('commands.jsonl:')[0].rstrip().split('\n')
        err=pre[-1];insn='';key='B generation: '+re.sub(r':.*','',err)
    groups[key].append((v,first,err,insn))
acc=sum(bool(v.get('b_stock_passed')) for v in progs)
L=[f'# {app}: accepted {acc} of {len(progs)} emitted verdicts; refusals grouped by verifier error',
   '',f'Source: `{d}/verdicts.json.gz`. The error line is the verifier line that ends the log; the B instruction is the last instruction line printed before it.','']
for key,items in sorted(groups.items(),key=lambda x:-len(x[1])):
    L+=[f'## {key}: {len(items)}','']
    sub=defaultdict(list)
    for it in items:sub[re.sub(r'\d+','N',it[2])[:160]].append(it)
    for s,its in sorted(sub.items(),key=lambda x:-len(x[1])):
        v,first,err,insn=its[0]
        L+=[f'- {len(its)} x `{err[:200]}`',f'  - example program `{v["name"]}` (type {v["prog_type"]}, source prog id {v["source_prog_id"]}); B instruction `{insn}`; evidence `{v["evidence"].split("/corpus/results/")[-1]}`']
    L.append('')
open(out,'w').write('\n'.join(L)+'\n')
print('\n'.join(L)[:3000])
