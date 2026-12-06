import json,re,struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
R=Path('/workspaces/kprog-raw/xtetlimit137');key='x86_kvm_corpus_20261201_164031_677736-post-13aOPX'
source=Path('/var/tmp/kprog-tmp/xtetlimit137/reconstructed.c')
lines=source.read_text().splitlines();site={};last=None
for i,line in enumerate(lines,1):
 m=re.search(r'/\* 0x([0-9a-f]+):',line)
 if m:last='0x'+m[1]
 if last:site[i]=last
records=json.loads((R/'btf-source-records.json').read_text());matched=[];mismatches=[]
for q in records:
 if not q['file'].endswith('trusted_x86.bpf.c'):continue
 line=q['line']
 if not(0<line<=len(lines) and lines[line-1]==q['text']):mismatches.append(dict(B=q['B'],line=line));continue
 q['P']=site.get(line);matched.append(q)
assert matched
(R/'mapping-mismatches.json').write_text(json.dumps(mismatches)+'\n')
terminal=json.loads((R/'instruction-evidence.json').read_text());B=terminal['B'];at=next(q for q in matched if q['B']==B)
# Preserve the source's own attribution; no header instruction is assigned a native P.
terminal['exact_source_match']=True;terminal['native_P']=at['P'];terminal['source_line']=at['line']
(R/'instruction-evidence.json').write_text(json.dumps(terminal,indent=2)+'\n')
with (R/'candidate-gen'/key/'trusted_x86.bpf.o').open('rb') as f:
 e=ELFFile(f);code=e.get_section_by_name('kprobe/trusted').data();instructions=list(struct.iter_unpack('<BBhi',code))
pubs=[]
for i,q in enumerate(records):
 if q not in matched or q.get('P')!='0x1d30':continue
 end=records[i+1]['B'] if i+1<len(records) else len(instructions)
 pubs.extend(dict(B=b,opcode=hex(instructions[b][0]),dst=instructions[b][1]&15,src=instructions[b][1]>>4,offset=instructions[b][2],immediate=instructions[b][3]) for b in range(q['B'],end))
(R/'publication-evidence.json').write_text(json.dumps(dict(request='post-13aOPX',P='0x1d30',source_matches=len(matched),instruction_count=len(pubs),B_instructions=pubs,terminal_B=B,terminal_P=at['P']),indent=2)+'\n')
print('P0x1d30 instructions',len(pubs),'terminal B',B,'P',at['P'],'exact source records',len(matched))
