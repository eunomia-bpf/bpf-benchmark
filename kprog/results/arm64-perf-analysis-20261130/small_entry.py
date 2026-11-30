#!/usr/bin/env python3
"""Read BCC ELF/tag evidence and source return/frame contracts; execute no P."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import csv,hashlib,struct,subprocess
OUT=Path(__file__).resolve().parent
ROOT=Path('/workspaces/repository')
records=list(csv.DictReader((OUT/'program-counters.tsv').open(),delimiter='\t'))

def write(name,rows):
    with (OUT/name).open('w') as f:
        w=csv.DictWriter(f,list(rows[0]),delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(rows)
provenance=[];instructions=[]
for tool,symbol in [('vfsstat','fentry_vfs_open'),('syscount','sys_exit')]:
    p=ROOT/'vendor/build/.bcc-libbpf/arm64/output'/(tool+'.bpf.o')
    with p.open('rb') as f:
        elf=ELFFile(f);syms=elf.get_section_by_name('.symtab');s=next(s for s in syms.iter_symbols() if s.name==symbol)
        idx=s['st_shndx'];start=s['st_value'];size=s['st_size'];original=elf.get_section(idx).data()[start:start+size];raw=bytearray(original)
        for rs in elf.iter_sections():
            if rs['sh_type']!='SHT_REL' or rs['sh_info']!=idx:continue
            for rel in rs.iter_relocations():
                off=rel['r_offset']-start
                if not 0<=off<size:continue
                target=syms.get_symbol(rel['r_info_sym']);section=elf.get_section(target['st_shndx']).name if isinstance(target['st_shndx'],int) else target['st_shndx']
                if rel['r_info_type']!=1 or raw[off]!=0x18:raise ValueError((p,symbol,off))
                pseudo=2 if section in ['.bss','.data','.rodata'] else 1
                raw[off+1]=(raw[off+1]&15)|(pseudo<<4);raw[off+4:off+8]=bytes(4);raw[off+12:off+16]=bytes(4)
        tag=hashlib.sha256(raw).hexdigest()[:16]
        matches=[r for r in records if r['source']=='arm64-BCC' and r['phase']=='post_rejit' and r['original_tag']==tag]
        expected=[r for r in records if r['source']=='arm64-BCC' and r['phase']=='post_rejit' and r['program']==symbol]
        provenance.append(dict(object=str(p),object_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),symbol=symbol,input_bytes=size,normalized_tag=tag,timed_tags=','.join(r['original_tag'] for r in expected),matched_native_ids=','.join(r['id'] for r in matches),status='exact semantic tag match' if matches else 'NO MATCH; current object is not substituted for timed original'))
        if tool=='vfsstat':
            if len(matches)!=1 or tag!='88848b4f70304f6c':raise ValueError('VFS match changed')
            labels=['move constant1 to BPF R1','LD_IMM64 map-value stats (first slot)','LD_IMM64 second slot','atomic64 ADD at stats+24; result not fetched','move constant0 to BPF R0','exit']
            for i in range(0,size,8):
                op,regs,offset,imm=struct.unpack('<BBhi',original[i:i+8])
                instructions.append(dict(index=i//8,ELF_word=original[i:i+8].hex(),tag_normalized_word=raw[i:i+8].hex(),opcode=hex(op),dst=regs&15,src=regs>>4,offset=offset,imm=imm,meaning=labels[i//8]))
write('bcc-atomic-input-provenance.tsv',provenance);write('vfs-open-BPF-input.tsv',instructions)
ref='efda1c107';kernel='83e0fabe355d6cf682ba9ce2bb575f1ee1214a16'
specs=[(ref,'kprog/x86/native_lab/native_link/src/main.rs',None,['const A64_MOV_X7_X0:','append_u32(&mut blob, A64_MOV_X7_X0);']),(kernel,'arch/arm64/net/bpf_jit_comp.c','vendor/linux-framework',['reg_used = ctx->native->callee_saved_mask;','if (ctx->native || ctx->prog->aux->exception_boundary)','find_used_callee_regs(ctx);','if (ctx->fp_used) {','emit(A64_MOV(1, bpf2a64[BPF_REG_0], A64_R(0)), &ctx);','case BPF_ADD:']),(kernel,'arch/x86/net/bpf_jit_comp.c','vendor/linux-framework',['callee_regs[i] = native->callee_saved_mask & BIT(i);','push_callee_regs(&p, callee_regs);']),(kernel,'kernel/bpf/core.c','vendor/linux-framework',['int bpf_prog_calc_tag(struct bpf_prog *fp)'])]
sources=[];text=['# Small-entry frame and return evidence\n\nRecorded source and retained input only; no linking, compilation, verifier or guest execution.\n']
for rev,path,repo,anchors in specs:
    raw=subprocess.check_output(['git']+(['-C',repo] if repo else [])+['show',rev+':'+path],cwd=ROOT);lines=raw.decode().splitlines();loc=[]
    for a in anchors:
        found=[i for i,l in enumerate(lines) if a in l]
        if not found:raise ValueError((path,a))
        for i in found:
            loc.append(str(i+1));text.append(f'\n## {rev}:{path}:{i+1}\n\n```text\n'+'\n'.join(f'{j+1}: {lines[j]}'.rstrip() for j in range(max(i-2,0),min(i+9,len(lines))))+'\n```\n')
    sources.append(dict(revision=rev,path=path,sha256=hashlib.sha256(raw).hexdigest(),anchor_lines=','.join(loc),scope='reference source; not installed instruction capture'))
write('small-entry-sources.tsv',sources);(OUT/'small-entry-source-evidence.md').write_text(''.join(text))
layout=[
 dict(component='installed total',native_bytes=160,JIT_bytes=88,difference=72,evidence_class='measured lengths from counter receipt; not a byte partition'),
 dict(component='native five-pair preservation versus no BPF callee registers',native_bytes=40,JIT_bytes=0,difference=40,evidence_class='reference source subset for ordinary non-exception entry'),
 dict(component='forced native BPF-frame-base move',native_bytes=4,JIT_bytes=0,difference=4,evidence_class='reference source subset; native fp_used forced true'),
 dict(component='second identical return-value move at blob/kernel boundary',native_bytes=4,JIT_bytes=0,difference=4,evidence_class='redundant reference-source instruction; first ABI transfer excluded here'),
 dict(component='unassigned size difference after those source subsets',native_bytes='',JIT_bytes='',difference=24,evidence_class='arithmetic residual, NOT an observed code category'),
 dict(component='unmodified-P linking body model',native_bytes=52,JIT_bytes=28,difference=24,evidence_class='conditional model only: unchanged9-instruction P and3-word JIT address materialization')]
write('small-entry-size-accounting.tsv',layout)
print('BCC provenance',[(r['symbol'],r['normalized_tag'],r['status']) for r in provenance]);print('VFS input instructions',len(instructions),'source files',len(sources))
