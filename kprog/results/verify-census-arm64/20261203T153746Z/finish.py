from pathlib import Path
import csv,hashlib,json,subprocess,shutil
R=Path('/workspaces/kprog-raw/acensus20');D=Path((R/'receipt-dir').read_text().strip());ROOT=Path('/workspaces/repository');O=R.parent/'acensus2'
p=R/'receipt.py';s=p.read_text().replace('38 refused-to-accepted','37 refused-to-accepted');p.write_text(s);shutil.copyfile(p,D/'receipt.py')
p=D/'README.md';s=p.read_text().replace('38 refused-to-accepted','37 refused-to-accepted');s=s.replace('load-errors.json retains the exact message, source/tool identity and B hash.','Seven new loads report that errno; five also retain a checker refusal message. load-errors.json retains all seven messages, source/tool identities and B hashes.');s=s.replace('verification-tool commit and log.','batch-recorded verification-tool commit and log. tool-provenance.tsv also records the archived guest-script and verify-b executable hashes. The batch commit identifies the recorded tool revision; the executable digest identifies the binary actually transferred.');p.write_text(s)
provenance=[];x=json.load(open(R/'new-originals.json'))
for phase in sorted({v['phase'] for v in x.values()}):
 a=json.load(open(O/(phase+'-identity.json')));f=a['files'];script='repository/kprog/verify/verify_guest.py';binary='kprog-raw/verify-arm64-20261202/bin/verify-b'
 h=hashlib.sha256(subprocess.check_output(['git','show',a['verify_commit']+':kprog/verify/verify_guest.py'],cwd=ROOT,stdin=subprocess.DEVNULL)).hexdigest()
 assert h==f[script],phase
 provenance.append(dict(phase=phase,batch_verify_commit=a['verify_commit'],guest_script_sha256=f[script],guest_script_matches_commit=True,verify_b_sha256=f[binary]))
with (D/'tool-provenance.tsv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(provenance[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(provenance)
shutil.copyfile(R/'finish.py',D/'finish.py')
rows=list(csv.DictReader((D/'verdicts.tsv').open(),delimiter='\t'));counts=list(csv.DictReader((D/'counts.tsv').open(),delimiter='\t'));ids=json.load(open(D/'identities.json'));old=json.load(open(ROOT/ids['predecessor']/'identities.json'))['retained'];trans=list(csv.DictReader((D/'transitions.tsv').open(),delimiter='\t'))
assert len(rows)==325 and len(ids['retained'])==325 and len({v['key'] for v in rows})==325
assert sum(v['status']=='accepted' for v in rows)==185 and sum(v['status']=='refused' for v in rows)==140
assert len(trans)==37 and all(v['direction']=='refused-to-accepted' for v in trans)
assert all(ids['retained'][k]==v for k,v in old.items())
assert all(int(v['loaded'])==int(v['with_P']) for v in counts)
with (D/'file-sha256.tsv').open('w') as f:
 for p in sorted(D.iterdir()):
  if p.is_file() and p.name!='file-sha256.tsv':f.write(hashlib.sha256(p.read_bytes()).hexdigest()+'\t'+p.name+'\n')
paths=[str(p.relative_to(ROOT)) for p in sorted(D.iterdir()) if p.is_file()];(R/'commit-paths.txt').write_text('\n'.join(paths)+'\n')
(R/'commit-message.txt').write_text('Record completed arm64 census collection and loader outcomes\n\nPreserve 325 per-program records: 185 accepted and 140 refused.\nRecord 37 gains and zero losses against the 12-02 baseline, original\nsource intervals, archive identities and the two ENOSPC outcomes\nwithout a checker refusal message.\n')
print('VALIDATED',len(rows),'requests;',len(old),'predecessor identities unchanged;',len(provenance),'tool archive identities;',len(paths),'receipt files')
print('RECEIPT',D)
