#!/usr/bin/env python3
"""Read retained LSE words and committed decoder rules, without running target code."""
from pathlib import Path
from io import BytesIO, StringIO
from elftools.elf.elffile import ELFFile
import csv, hashlib, json, re, subprocess
OUT=Path(__file__).resolve().parent
REF='b8efddcb5629752e36f0af4c5b02746e4afb205a'
LINK='3f247892823da630fdedfcf858abfedce82897ba'
SERVICE='5e6c72a5226058ead926c52ed95a71520527641e'
def get(ref,path):return subprocess.check_output(['git','show',ref+':'+path],stdin=subprocess.DEVNULL)
def sha(b):return hashlib.sha256(b).hexdigest()
def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,rows[0].keys(),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
payload=json.loads(get('f07e66a71761fe91df8cf50118fd6df645000243','kprog/results/arm64-offstack-20261130/post-loader-refresh-payloads.json'))
metrics=list(csv.DictReader(StringIO(get(REF,'kprog/results/arm64-perf-analysis-20261130/lse-entry-refresh.tsv').decode()),delimiter='\t'))
rows=[]
for r in metrics:
    expected=json.loads(r['reported_after_atomics'])
    if not expected:continue
    dis=Path(r['saved_after_disassembly']); data=dis.read_bytes()
    if sha(data)!=r['saved_after_disassembly_sha256']:raise ValueError('saved listing identity changed')
    raw=Path(r['after_object']).read_bytes()
    if sha(raw)!=r['after_object_sha256']:raise ValueError('producer object identity changed')
    elf=ELFFile(BytesIO(raw)); syms=[s for s in elf.get_section_by_name('.symtab').iter_symbols() if s.name==r['entry'] and s['st_info']['type']=='STT_FUNC']
    if len(syms)!=1:raise ValueError('ambiguous sampled function')
    sym=syms[0]; sec=elf.get_section(sym['st_shndx']); start=sym['st_value']; off=start-sec['sh_addr']; code=sec.data()[off:off+sym['st_size']]
    if sha(code)!=r['after_symbol_sha256']:raise ValueError('sampled function identity changed')
    count={}
    for line in data.decode().splitlines():
        m=re.match(r'^\s*([0-9a-f]+):\s+([0-9a-f]{8})\s+(ldadd\w*|ldset\w*)\s+(.*)$',line)
        if not m:continue
        pc=int(m[1],16); word=int(m[2],16); mnemonic=m[3]; relative=pc-start
        if not 0<=relative<len(code) or word!=int.from_bytes(code[relative:relative+4],'little'):raise ValueError('atomic listing differs from producer function')
        if word & 0x3b200c00 != 0x38200000:raise ValueError('sample is outside explicit LSE source class')
        rs=(word>>16)&31; rt=word&31; rn=(word>>5)&31
        count[mnemonic]=count.get(mnemonic,0)+1
        rows.append(dict(app=r['app'],entry=r['entry'],object=r['after_object'],object_sha256=r['after_object_sha256'],symbol_sha256=r['after_symbol_sha256'],object_pc=hex(pc),relative_offset=hex(relative),word=hex(word),mnemonic=mnemonic,operands=m[4].strip(),width_bits=8 << (word>>30),input_Rs=rs,result_Rt=rt,address_Rn=rn,result_aliases_input=rt==rs,result_aliases_address=rt==rn,source_predicted_killed_map_register='x'+str(rt) if rt<31 else 'XZR:no identity',source_predicted_load_metadata_destination=rt if rt<31 else 65535,generator_family='LDADD/fetch_add' if mnemonic.startswith('ldadd') else 'LDSET/fetch_or',generator_aux=3 if mnemonic.endswith('al') else 0,disassembly=str(dis),disassembly_sha256=sha(data),scope='static word and source rule only; Rust/generator/simulator not executed; no final blob/load-site/stock-verifier/runtime verdict'))
    if count!=expected:raise ValueError('sampled atomic inventory differs from published receipt')
write('lse-register-effects.tsv',rows)
sources=[]
for role,ref,path,lo,hi in [
 ('register-write classification',LINK,'kprog/x86/native_lab/native_link/src/main.rs',1255,1315),
 ('fixed-point map-fact invalidation',LINK,'kprog/x86/native_lab/native_link/src/main.rs',2104,2135),
 ('emitter map-fact invalidation',LINK,'kprog/x86/native_lab/native_link/src/main.rs',2368,2405),
 ('final load-destination classification',LINK,'kprog/x86/native_lab/native_link/src/main.rs',2194,2237),
 ('simulator mnemonic and operand mapping',SERVICE,'kprog/arm64/micro-prog/generate_micro_sim_proofs.py',524,532),
 ('simulator operands before result write',SERVICE,'kprog/arm64/arm64_sim_local_bpf.h',1910,1965),
 ('simulator atomic dispatch',SERVICE,'kprog/arm64/arm64_sim_local_bpf.h',2228,2233),
]:
    data=get(ref,path)
    pins=payload['native_link']['source_sha256'] if ref==LINK else payload['sources']['committed_bundle_hashes']
    if sha(data)!=pins[path]:raise ValueError('source differs from packaged receipt: '+path)
    block=b''.join(data.splitlines(keepends=True)[lo-1:hi])
    sources.append(dict(role=role,revision=ref,path=path,source_sha256=sha(data),first_line=lo,last_line=hi,block_sha256=sha(block),scope='receipt-pinned source inspection only; no compile, decoder execution, proof or runtime validation'))
write('lse-effects-sources.tsv',sources)
print('SAMPLED',len(rows),'atomic words; input/result alias',sum(r['result_aliases_input'] for r in rows),'address/result alias',sum(r['result_aliases_address'] for r in rows))
print('DESTINATIONS',sorted({r['result_Rt'] for r in rows}),'WIDTHS',sorted({r['width_bits'] for r in rows}),'SOURCE RECORDS',len(sources))
