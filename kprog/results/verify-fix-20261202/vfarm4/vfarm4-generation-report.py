from pathlib import Path
from elftools.elf.elffile import ELFFile
import collections,datetime,hashlib,json,shutil
V=Path('/workspaces/kprog-raw/verify-arm64-20261202');F=Path('/workspaces/repository/kprog/results/verify-fix-20261202/vfarm4')
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
rows=[l.split('\t') for l in (V/'requests.tsv').read_text().splitlines()];keys=json.loads((V/'vfarm4-keys.json').read_text())
apps=collections.defaultdict(collections.Counter);records=[]
for r in rows:
 apps[r[1]]['requests']+=1
 if not r[3]:apps[r[1]]['no-P']+=1;continue
 key=r[0]+'-'+r[2];d=V/'gen-head'/key;g=json.loads((d/'gen.json').read_text());assert g['status']=='generated',(key,g)
 assert json.loads((d/'cache.json').read_text())['key']==keys[key],key
 b=d/'trusted_arm64.bpf.o'
 with b.open('rb') as f:
  elf=ELFFile(f);assert elf['e_machine']=='EM_BPF';size=b.stat().st_size
  for section in elf.iter_sections():
   if section['sh_type']!='SHT_NOBITS':assert section['sh_offset']+section['sh_size']<=size
  assert elf.get_section_by_name('.symtab') is not None
 a=json.loads((d/'artifacts.json').read_text());inherited='/vfarm2/' in a['native_proof_object']
 apps[r[1]]['generated']+=1
 records.append(dict(run=r[0],app=r[1],post=r[2],entry=r[3],native_sha256=sha(r[4]),metadata_sha256=sha(r[5]),B_sha256=sha(b),B_bytes=size,cache_key=keys[key],packet_bounds_binary='runner/build-llvmbpf/native_loader/packet-bounds' if inherited else str(V/'vfarm4-src/packet-bounds'),source_identity_reference_commit='d046ba65a7b1635b662806e5da7563f742a91f26',generation=g))
assert len(records)==325 and len(set(keys.values()))==232
for line in (V/'vfarm4-binaries.sha256').read_text().splitlines():
 digest,path=line.split(None,1);assert sha(path)==digest,path
image=Path('/workspaces/.agent-state/kprog-ck/build-arm64/arch/arm64/boot/Image');assert hashlib.md5(image.read_bytes()).hexdigest()=='065adde5e59bd2c7e5849a33265ac514'
j=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),source_identity_reference_commit='d046ba65a7b1635b662806e5da7563f742a91f26',requests=len(rows),with_P=len(records),no_P=len(rows)-len(records),distinct_cache_keys=232,ELF_checked=325,ELF_passed=325,initial_complete_generation_records=42,apps=apps,requests_sha256=sha(V/'requests.tsv'))
(F/'generation.json').write_text(json.dumps(j,indent=2)+'\n')
(F/'generation.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in records))
for name in ['vfarm4-source.json','vfarm4-source-identities.json','vfarm4-binaries.sha256','vfarm4-keys.json','vfarm4-generation-report.py','vfarm4-elf-preflight.json']:
 shutil.copyfile(V/name,F/name)
p=F/'README.md';s=p.read_text();s+='\nGeneration completed for all 325 requests with P. `generation.json` records\nthe per-application totals, input-set digest and ELF checks.\n`generation.jsonl` records each native input, metadata, cache key and B digest.\nThe 24 requests with no recorded P are counted separately.\n';p.write_text(s)
print(json.dumps(j,indent=2),flush=True)
