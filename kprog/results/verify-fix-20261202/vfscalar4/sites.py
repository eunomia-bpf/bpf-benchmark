"""Map scalar-refusal B instructions to retained generated C and native steps."""
import csv,gzip,re,subprocess,sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
req,gen,out=map(Path,sys.argv[1:4]);vdirs=list(map(Path,sys.argv[4:]))
rows=[l.split('\t') for l in req.read_text().splitlines()]
def one(f):
    key=f[0]+'-'+f[2]
    log=next((p/f'{key}.log.gz' for p in vdirs if (p/f'{key}.log.gz').is_file()),None)
    if log is None:return None
    lines=gzip.open(log,'rt').read().splitlines()
    errors=[s for s in lines if re.fullmatch(r"R\d+ invalid mem access 'scalar'",s)]
    if not errors:return None
    pos=lines.index(errors[-1]);insn=next((s for s in reversed(lines[:pos]) if re.match(r'^\d+: \(',s)),'')
    num=int(insn.split(':',1)[0]);obj=gen/key/'trusted_x86.bpf.o'
    mapping=subprocess.check_output(['llvm-addr2line-18','-e',str(obj),'-f','-i',hex(num*8)],text=True)
    linenos=re.findall(r'trusted_x86\.bpf\.c:(\d+)',mapping)
    pc=statement=comment=''
    line=int(linenos[-1]) if linenos else 0
    source=Path(f[4]).parent/'trusted_x86.bpf.c'
    if line and source.is_file():
        text=source.read_text().splitlines()
        if line<=len(text):
            statement=text[line-1].strip()
            prior=text[max(0,line-12):line]
            comment=next((s.strip() for s in reversed(prior) if re.match(r'\s*/\* 0x',s)),'')
            match=re.search(r'/\* (0x[0-9a-f]+):',comment)
            pc=match.group(1) if match else ''
    return [f[1],f[2],f[3],errors[-1],insn.split(';',1)[0].strip(),str(line),pc,comment,statement,mapping.replace('\n',' | ')]
with ThreadPoolExecutor(4) as pool:result=[r for r in pool.map(one,rows) if r]
out.parent.mkdir(parents=True,exist_ok=True)
with out.open('w') as stream:
    w=csv.writer(stream,delimiter='\t',lineterminator='\n');w.writerow(['app','post','entry','error','B_instruction','C_line','P_offset','P_instruction','C_statement','inline_source_map']);w.writerows(result)
print('scalar sites',len(result),flush=True)
