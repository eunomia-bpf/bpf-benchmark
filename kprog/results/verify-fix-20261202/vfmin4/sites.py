"""Record current refusal instructions and the native instruction they model."""
import csv,gzip,json,re,subprocess,sys
from pathlib import Path
D=Path('/workspaces/kprog-raw/verify-fix-min-20261202')
sys.path.insert(0,'kprog');import trusted_service
sys.path.insert(0,'kprog/x86');import trusted_specializer as specializer
rows=[]
for line in (D/'requests-94.tsv').read_text().splitlines():
    f=line.split('\t');key=f[0]+'-'+f[2];g=D/'gen-vfmin4'/key;v=D/'verdicts-vfmin4'/(key+'.json')
    if not v.is_file():continue
    verdict=json.loads(v.read_text());status=verdict['status'];error=insn=mapping=comment=statement='';lineno=''
    if status!='accepted':
        log=gzip.open(v.with_suffix('.log.gz'),'rt').read() if v.with_suffix('.log.gz').is_file() else verdict.get('error','')
        tail=[s for s in log.split('--- stderr\n',1)[-1].splitlines() if s.strip() and not re.match(r'^(verification time |stack depth |processed \d+ insns|Looks like|cur state:|old state:)',s)]
        error=tail[-1] if tail else ''
        insn=next((s for s in reversed(tail[:-1]) if re.match(r'^\d+: \(',s)),'')
        if insn:
            mapping=subprocess.check_output(['llvm-addr2line-18','-e',str(g/'trusted_x86.bpf.o'),'-f','-i',hex(int(insn.split(':',1)[0])*8)],text=True)
            matches=re.findall(r'trusted_x86\.bpf\.c:(\d+)',mapping)
            if matches:
                lineno=int(matches[-1]);source=g/'trusted_x86.bpf.c'
                if not source.exists():
                    md=trusted_service.normalize(json.loads(Path(f[5]).read_text()))
                    instructions,functions,exit_addr,rodata=specializer.gen.parse_native_linked_program('trusted_x86',g)
                    abi=specializer.kernel_functions(Path(f[4]).read_bytes(),{m['name'] for m in md['maps']},'/sys/kernel/btf/vmlinux') if md.get('kernel_kfunc_context') else {}
                    text=specializer.gen.render_program('trusted_x86',instructions,functions,kind=specializer.context_kind(md['prog_type']),exit_addr=exit_addr,rodata16=rodata,program_section=md['section'],trusted_map_bindings=[dict(native_symbol=m['name'],value_offset=m.get('value_offset')) for m in md['maps']],kernel_functions=abi)
                    source.write_text(text.replace('#include "../x86_sim_local_bpf.h"','#include '+json.dumps(str(specializer.ROOT/'kprog/x86/x86_sim_local_bpf.h'))))
                text=source.read_text().splitlines()
                if lineno<=len(text):
                    statement=text[lineno-1].strip()
                    comment=next((s.strip() for s in reversed(text[max(0,lineno-12):lineno]) if re.match(r'\s*/\* 0x',s)),'')
    rows.append([f[1],key,f[3],status,error,insn.split(';',1)[0].strip(),lineno,comment,statement,mapping.replace('\n',' | ')])
with (D/'sites-vfmin4.tsv').open('w') as out:
    writer=csv.writer(out,delimiter='\t',lineterminator='\n');writer.writerow(['app','key','entry','status','error','B_instruction','C_line','P_instruction','C_statement','source_map']);writer.writerows(rows)
print('recorded',len(rows),flush=True)
