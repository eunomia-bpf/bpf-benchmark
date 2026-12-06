from pathlib import Path
import gzip,json,re,hashlib,subprocess
from elftools.elf.elffile import ELFFile
from io import BytesIO
r=Path('/workspaces/kprog-raw/xlsframe75');g=Path('/workspaces/kprog-raw/xlsframe74/gen/x86_kvm_corpus_20261201_143829_608812-post-LSEu4v');b=g/'trusted_x86.bpf.o';p=next((r/'payload-verdicts').glob('*.log.gz'));ls=gzip.open(p,'rt').read().splitlines();ix=next(i for i,l in enumerate(ls) if 'pointer += pointer' in l)
(r/'instruction-neighborhood.txt').write_text('\n'.join(ls[ix-13:ix+2])+'\n')
with b.open('rb') as f:
 e=ELFFile(f);sec=e.get_section_index('kprobe/trusted');syms=e.get_section_by_name('.symtab')
 candidates=[(x['st_value'],x.name) for x in syms.iter_symbols() if x['st_shndx']==sec and x.name.startswith('LBB') and x['st_value']<=6416*8]
 pc,name=max(candidates);blocks=[dict(compiler_label=name,start_instruction=pc//8)]
 d=dict(request='post-LSEu4v',app='tracee',source_commit='cdbe6c87b9c251e3b8a1bb28c0dbd1f9ce5e9617',verdict='refused',processed=719,first_refusal_instruction=6416,reason='R3 pointer += pointer prohibited',frame=json.loads((r/'payload-frames.log').read_text()),native_pc='0x1d1d',native_instruction='mov rcx,QWORD PTR [rax]',source_line=6798,blocks=blocks,artifact_sha256=hashlib.sha256(b.read_bytes()).hexdigest(),claim='reserved',claim_exit=1,index_add_exit=0,loads=1,observed=dict(tag_load_instruction=6408,tag_load_interval='0..4294967295',tag_mask_instruction=6410,tag_mask_interval='0..255',tag_branch_instruction=6412,tag_branch_value=4,payload_register='R9',payload_type='map_value(config_map, off=16)',addition_base='private stack arena + 1856',addition_instruction=6416),next_step='Preserve the type-discriminator/payload relation at the 0x1d1d load when lowering initialized private spill lifetimes. Keep discriminator components in checker-tracked frame storage or reconstruct their proven definitions; retain frame total <=512 bytes and P semantics. Generate only post-LSEu4v, compare against this retained B and claim before one load of a different B.')
(r/'measured-cause.json').write_text(json.dumps(d,indent=2)+'\n')
print('evidence recorded; block',blocks,'; refusal B6416; native 0x1d1d; rounded chain 512 B')
