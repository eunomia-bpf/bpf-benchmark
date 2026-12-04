from pathlib import Path
import json,subprocess,csv,collections,gzip,re,tarfile,shutil,hashlib
R=Path('/workspaces/kprog-raw/copyhelper/round6');T=Path('/workspaces/.agent-state/kprog-lanes/coordinator/tools');D=R/'receipt';D.mkdir(exist_ok=True)
rs=json.loads((R/'comparisons.json').read_text());before=json.loads((R/'before.json').read_text())
logs=list(dict.fromkeys(x['log'] for x in rs if x.get('log')))
with (R/'vlog.tsv').open('w') as f:
 subprocess.run(['python3',str(T/'vlog.py'),*logs],stdout=f,check=True,stdin=subprocess.DEVNULL)
summary={l.split('\t')[0]:l.rstrip('\n').split('\t')[1:] for l in (R/'vlog.tsv').read_text().splitlines()}
E=R/'checker-windows';E.mkdir(exist_ok=True)
for x in rs:
 if x.get('log') in summary:
  v=summary[x['log']];x.update(B_index=v[1],checker_message=v[2],processed=v[3],stack=v[4])
 if x['status']!='refused' or not x.get('log'):continue
 tail=collections.deque(maxlen=38);window=None;remaining=0
 path=Path(x['log']);op=gzip.open if path.suffix=='.gz' else open
 with op(path,'rt',errors='replace') as f:
  for line in f:
   tail.append(line)
   if 'BPF program is too large.' in line or ('invalid' in line.lower() and 'libbpf:' not in line):
    window=list(tail);remaining=8
   elif window is not None and remaining:
    window.append(line);remaining-=1
 (E/(x['arch']+'-'+x['post']+'.txt')).write_text(''.join(window or tail))
 with_text=''.join(window or tail)
 m=re.search(r'BPF program is too large[.] Processed [0-9]+ insn',with_text)
 if m:
  x['checker_message']=m[0]
  loc=re.search(r'(?m)^(\d+):[^\n]*BPF program is too large',with_text)
  if loc:x['B_index']='B'+loc[1]
seen={(x['arch'],x['post']) for x in rs}
pending=[dict(arch=x['arch'],app=x['app'],post=x['post'],status='generation-pending',mode='awaiting-own-generation') for x in before if (x['arch'],x['post']) not in seen]
cols=['arch','app','post','status','mode','B_index','checker_message','processed','stack','B','log','comparison']
with (D/'programs.tsv').open('w') as f:
 w=csv.DictWriter(f,cols,delimiter='\t',extrasaction='ignore');w.writeheader();w.writerows(rs+pending)
with (D/'counts.tsv').open('w') as f:
 f.write('arch\tapp\trequests\taccepted_before_latest\taccepted_candidate\trefused_candidate\tpending\n')
 for arch in ['arm64','x86']:
  for app in ['tetragon','tracee','tracee-control']:
   match=lambda x:x['arch']==arch and (('tracee-control' if x['post']=='post-MK9IhI' else x['app'])==app)
   bs=[x for x in before if match(x)];xs=[x for x in rs if match(x)]
   if not bs:continue
   c=collections.Counter(x['status'] for x in xs)
   f.write('\t'.join(map(str,[arch,app,len(bs),sum(x['latest']['verdict']=='accepted' for x in bs),c['accepted'],c['refused'],len(bs)-c['accepted']-c['refused']]))+'\n')
with (D/'historical-retained-counts.tsv').open('w') as f:
 f.write('arch\tapp\trequests\taccepted_before_any_retained\taccepted_after_any_retained\n')
 for arch in ['arm64','x86']:
  for app in ['tetragon','tracee']:
   bs=[x for x in before if x['arch']==arch and x['app']==app];a={x['post'] for x in bs if x['before']=='accepted'}
   b=a|{x['post'] for x in rs if x['arch']==arch and x['app']==app and x['status']=='accepted'}
   f.write(f'{arch}\t{app}\t{len(bs)}\t{len(a)}\t{len(b)}\n')
(R/'comparisons.json').write_text(json.dumps(rs,indent=2)+'\n')
for name in ['comparisons.json','before.json','source-commit.txt','requests.tsv','x86-requests.tsv','native-input-identities.json','readonly-check.c','readonly-check.log','check-readonly.py','vlog.tsv','post-tOqwks-native-source-window.txt']:
 if (R/name).exists():shutil.copyfile(R/name,D/name)
for p in R.glob('*-identity.json'):shutil.copyfile(p,D/p.name)
for p in R.glob('*-guest-identity.txt'):shutil.copyfile(p,D/p.name)
gens=[dict(path=str(p),**json.load(open(p))) for name in ['gen','gen-x86'] for p in sorted((R/name).glob('*/gen.json'))]
(D/'generation-records.json').write_text(json.dumps(gens,indent=2)+'\n')
with tarfile.open(D/'checker-evidence.tar.gz','w:gz') as t:
 for name in ['checker-windows','contexts','verdicts']:
  if (R/name).exists():t.add(R/name,arcname=name)
print((D/'counts.tsv').read_text(),end='');print(dict(collections.Counter(x['status'] for x in rs)))
