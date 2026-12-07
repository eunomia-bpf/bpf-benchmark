"""Read counters from the first checker load and attribute the named regions."""
from pathlib import Path
import bisect, collections, csv, gzip, hashlib, json, subprocess
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xlsframe119');D=R/'diagnostic';CAP=1048576
with gzip.open(R/'btf-native-map.json.gz','rt') as f:mapping=json.load(f)
B=next((R/'gen').glob('*/trusted_x86.bpf.o'))
assert hashlib.sha256(B.read_bytes()).hexdigest()==mapping['B_sha256']
assert not mapping['generated_source_BTF_rows_mismatched']
assert (D/'preflight.tsv').read_text()=='B\tvisits\n'
rows={int(r['B']):int(r['visits']) for r in csv.DictReader((D/'visits.tsv').open(),delimiter='\t')}
assert not rows.get(CAP,0) and not rows.get(CAP+1,0)
counts={b:c for b,c in rows.items() if b<CAP}
processed=rows[CAP+2]
assert counts[0]==counts[1]
counts[0]=counts[1]=1
assert sum(counts.values())==processed
with B.open('rb') as f:
 e=ELFFile(f);slots=sum(e.get_section_by_name(n).data_size for n in ['kprobe/trusted','.text'])//8
assert max(counts)<slots
old=json.loads(subprocess.check_output(['zstd','-dc','/workspaces/kprog-raw/xlsframe100/grouped-visits.json.zst'],stdin=subprocess.DEVNULL))
owner={int(b,16):i for i,r in enumerate(old['call_regions']) for b in r['blocks']};heads=sorted(owner)
starts=[r['B'] for r in mapping['rows']];regions=collections.Counter();native=collections.Counter();unmapped=0
for b,c in counts.items():
 k=bisect.bisect_right(starts,b)-1
 p=mapping['rows'][k].get('P') if k>=0 else None
 j=bisect.bisect_right(heads,int(p,16))-1 if p else -1
 if j>=0:regions[owner[heads[j]]]+=c;native[p]+=c
 else:unmapped+=c
region=next(i for i,r in enumerate(old['call_regions']) if r['nearest_dominating_call']['P']=='0x1654')
sites={}
for p in ['0x1654','0x349a','0x349f','0x1b3a','0x350b','0x3522']:
 matches=[r['B'] for r in mapping['rows'] if r.get('P')==p]
 first=min(matches) if matches else None
 sites[p]=dict(first_B=first,first_B_visits=counts.get(first,0),all_lowered_instruction_visits=native[p])
out=dict(request='post-LSEu4v',candidate=mapping['source_commit'],B_sha256=mapping['B_sha256'],processed=processed,unmapped_visits=unmapped,P1654_region_visits=regions[region],P1654_region_percent=100*regions[region]/processed,sites=sites,load_count=1)
(R/'visit-summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out))
