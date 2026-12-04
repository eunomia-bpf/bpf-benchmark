import collections,csv,fcntl,gzip,importlib.util,json,os
from pathlib import Path
D=Path('/workspaces/kprog-raw/vindex2');O=Path('/workspaces/kprog-raw/vindex');idx=Path('/workspaces/kprog-raw/coordinator/vindex.tsv')
spec=importlib.util.spec_from_file_location('vindex','/workspaces/.agent-state/kprog-lanes/coordinator/tools/vindex.py');v=importlib.util.module_from_spec(spec);spec.loader.exec_module(v)
M={r['log']:r for r in json.loads((D/'all-matched.json').read_text())};U={r['log']:r for r in json.loads((D/'all-unmatched.json').read_text())}
# Keep phase-specific binary evidence. Directory-wide hashes do not bind earlier phases.
remove=[r for r in json.loads((D/'expanded-new.json').read_text()) if '/arange/' in r['log']];oldU={r['log']:r for r in json.loads((O/'all-unmatched.json').read_text())}
with idx.open('r+',newline='') as f:
 fcntl.flock(f,fcntl.LOCK_EX);original=f.read();rows=list(csv.DictReader(original.splitlines(),delimiter='\t'));bad={(r['key'],r['log']) for r in remove};removed=[r for r in rows if (r['key'],r['log']) in bad];assert len(removed)==len(remove)
 (D/'index-before-phase-correction.tsv.gz').write_bytes(gzip.compress(original.encode()));(D/'phase-association-corrections.json').write_text(json.dumps(dict(removed=removed,reason='Retain only phase-specific binary evidence; directory-wide binary hashes do not bind earlier phases.'),indent=2)+'\n')
 rows=[r for r in rows if (r['key'],r['log']) not in bad];f.seek(0);writer=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');writer.writeheader();writer.writerows(rows);f.truncate();f.flush();os.fsync(f.fileno())
for r in remove:M.pop(r['log'],None);U[r['log']]=dict(oldU[r['log']],remaining_reason='phase-specific verify-b binary checksum association missing')
# A hard link is another retained path to the same output, not another guest load.
bylog={}
for r in rows:bylog[(r['log'],r['key'])]=r
byinode=collections.defaultdict(list)
for log,item in M.items():
 try:st=Path(log).stat();byinode[(st.st_dev,st.st_ino,item['request'])].append(item)
 except OSError:pass
aliases=[]
for log,item in list(U.items()):
 try:st=Path(log).stat()
 except OSError:continue
 choices=byinode.get((st.st_dev,st.st_ino,item['request']),[]);keys={r['key'] for r in choices}
 if len(keys)!=1:continue
 source=choices[0];r=bylog.get((source['log'],source['key']))
 if r is None:continue
 context=json.loads(r['context']);result=v.add(r['object'],context,r['verdict'],log,'vindex2',b_digest=r['B_digest'])
 record=dict(log=log,request=item['request'],app=context['app'],verdict=r['verdict'],object=r['object'],key=result['key'],proof=dict(kind='hard-linked retained output',source_log=source['log'],device=st.st_dev,inode=st.st_ino))
 aliases.append(record);M[log]=record;del U[log]
(D/'hardlink-aliases.json').write_text(json.dumps(aliases,indent=2)+'\n');(D/'all-matched.json').write_text(json.dumps(list(M.values()),indent=2)+'\n');(D/'all-unmatched.json').write_text(json.dumps(list(U.values()),indent=2)+'\n')
print('aliases',len(aliases),'linked',len(M),'remaining',len(U),flush=True)
