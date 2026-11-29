"""Read canonical x86 hash lookup callees without rebuilding or executing them."""
from pathlib import Path
from elftools.elf.elffile import ELFFile
import datetime
import json
import os
import re
import resource
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
INPUTS=[(ROOT/'kinsn/module/x86/build/bpf_x86_native_lab.ko',{'kprog_htab_elem_k8'}),
        (Path('/workspaces/.agent-state/kprog-ck/build-x86/vmlinux'),{'bpf_map_lookup_elem','htab_map_lookup_elem','__htab_map_lookup_elem','htab_map_hash','lookup_nulls_elem_raw'})]


def main():
    os.sched_setaffinity(0,{16,18})
    resource.setrlimit(resource.RLIMIT_AS,(48*1024**3,48*1024**3))
    rows=[]
    for path,names in INPUTS:
        with path.open('rb') as stream:
            elf=ELFFile(stream)
            symbols=[dict(name=s.name,address=s['st_value'],bytes=s['st_size']) for s in elf.get_section_by_name('.symtab').iter_symbols() if s['st_info']['type']=='STT_FUNC' and any(s.name==n or s.name.startswith(n+'.') for n in names)]
        for symbol in symbols:
            stem='lookup-callee-'+symbol['name']
            command=['objdump','-dr','--no-show-raw-insn','--disassemble='+symbol['name'],str(path)]
            result=subprocess.run(command,text=True,capture_output=True)
            (HERE/(stem+'.dis')).write_text(result.stdout)
            (HERE/(stem+'.stderr')).write_text(result.stderr)
            result.check_returncode()
            instructions=[];relocations=[]
            for line in result.stdout.splitlines():
                match=re.match(r'^\s*([0-9a-f]+):\s+(\S+)\s*(.*)$',line)
                if match:
                    if match[2].startswith('R_X86_64_'):
                        relocations.append(dict(offset=int(match[1],16),kind=match[2],target=match[3]))
                    else:
                        instructions.append(dict(offset=int(match[1],16),op=match[2],args=match[3]))
            rows.append(dict(input=str(path),symbol=symbol,command=command,returncode=result.returncode,instructions=instructions,calls=[x for x in instructions if x['op'].startswith('call')],jumps=[x for x in instructions if x['op'].startswith('j')],relocations=relocations))
    result=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),revision=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),rows=rows,scope=['Current canonical x86 module/kernel static code, read-only. Captured runtime kallsyms resolves the fresh tracepoint target to kprog_htab_elem_k8.','Selected kernel functions cover the generic helper, hash map value wrapper, element lookup, hash computation and bucket traversal; direct external callees remain explicit boundaries.','Module ELF calls/returns and instrumentation can be relocated or patched on load; static listings are separate from live helper instruction captures.','Symbol bytes, static instruction/call counts and source structure supply code evidence; runtime helper latency and map/policy context remain separate.'])
    (HERE/'lookup-callee-review.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps([dict(name=x['symbol']['name'],bytes=x['symbol']['bytes'],instructions=len(x['instructions']),calls=x['calls'],relocations=x['relocations']) for x in rows],indent=2))


if __name__=='__main__':
    main()
