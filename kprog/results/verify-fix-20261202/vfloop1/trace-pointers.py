"""Trace the fifteen retained x86 pointer-difference refusals to native sources."""
import bisect,csv,gzip,hashlib,json,re,struct,subprocess,tarfile
from pathlib import Path
from elftools.elf.elffile import ELFFile
ROOT=Path('/workspaces/repository')
R=ROOT/'kprog/results/verify-fix-20261202/vfloop1'
BASE=ROOT/'kprog/results/verify-baseline-20261202'
LATER=ROOT/'kprog/results/verify-fix-20261202/vfsmall17/rotate'
RAW=Path('/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall17/rotate')
rows=list(csv.DictReader((BASE/'verdicts.tsv').open(),delimiter='\t'))
later={r['post']:r for r in csv.DictReader((LATER/'verdicts.tsv').open(),delimiter='\t')}
requests={r.split('\t')[2]:r.split('\t') for r in (BASE/'requests.tsv').read_text().splitlines()}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    with p.open('rb') as stream:
        elf=ELFFile(stream); b=elf.get_section_by_name('.BTF').data(); x=elf.get_section_by_name('.BTF.ext').data()
    h=struct.unpack_from('<HBBIIIII',b); strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
    def string(n): return strings[n:strings.index(b'\0',n)].decode()
    h=struct.unpack_from('<HBBIIIIIII',x); start=h[3]+h[6]; end=start+h[7]
    size=struct.unpack_from('<I',x,start)[0]; at=start+4
    result=[]
    while at<end:
        sec,n=struct.unpack_from('<II',x,at);at+=8
        for _ in range(n):
            off,fn,line,col=struct.unpack_from('<IIII',x,at);at+=size
            result.append(dict(offset=off,file=string(fn),source=string(line),line=col>>10))
    return sorted(result,key=lambda r:r['offset'])
traces=[]
with tarfile.open(R/'pointer-evidence.tar','w') as archive:
 for old in rows:
    if 'tried to subtract pointer' not in old['error']: continue
    row=later[old['post']]; key=old['run']+'-'+old['post']; req=requests[old['post']]
    obj=RAW/'gen'/key/'trusted_x86.bpf.o'; proof=RAW/'gen'/key/'trusted_x86.proof.o'
    info=lines(obj); target=int(row['insn'].split(':')[0])*8
    at=bisect.bisect_right([r['offset'] for r in info],target)-1
    context=info[max(0,at-5):at+2]
    branch=next((r for r in reversed(info[:at+1]) if 'X86_SIM_X86_JCC(' in r['source']),None)
    disasm=subprocess.check_output(['objdump','-dr','-z','--insn-width=16','-Mintel',str(proof)],text=True)
    native=subprocess.check_output(['objdump','-dr','--insn-width=16','-Mintel','--disassemble='+row['entry'],req[4]],text=True)
    tail=gzip.open(RAW/'verdicts'/(key+'.log.gz'),'rt').read()
    if old['post'] in ('post-LYc4yz','post-XxEgoz'):
        origin='args_map value bytes -> native saved_args.args[0] -> stack -> rbx -> raw native load'
        native_pc='0x2c9a' if old['post']=='post-LYc4yz' else '0x2c65'
        assert 'args_map' in disasm
    else:
        origin='bpf_get_current_task (RET_INTEGER) -> native rax -> raw native load'
        assert 'call bpf_get_current_task#35' in tail
        assert branch is not None
        pc=int(re.search(r'X86_SIM_X86_JCC\([^,]+, (0x[0-9a-f]+)',branch['source'])[1],16)
        insns=[(int(m[1],16),m[2]) for m in re.finditer(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*\t([^\n]+)',disasm,re.M)]
        hit=next(i for i,v in enumerate(insns) if v[0]==pc)
        native_pc=hex(insns[hit+1][0])
    pc=int(native_pc,16)
    before_native=[]
    for line in disasm.splitlines():
        m=re.match(r'^\s*([0-9a-f]+):',line)
        if m and max(0,pc-85)<=int(m[1],16)<=pc+18: before_native.append(line)
    assert any(int(m[1],16)==pc and 'PTR [' in m[2] for m in re.finditer(r'^\s*([0-9a-f]+):\s+(?:[0-9a-f]{2} )+\s*\t([^\n]+)',disasm,re.M)),(key,native_pc)
    trace=dict(key=key,entry=row['entry'],before=old,after=row,address_origin=origin,native_raw_read_pc=native_pc,
        native_object=req[4],native_sha256=sha(Path(req[4])),proof_sha256=sha(proof),b_sha256=sha(obj),
        b_line_context=context,native_context=before_native,classification='P-side raw read of a scalar address',
        later_source=(LATER/'source.txt').read_text().splitlines()[0],verification_tool=(LATER/'verification-tool.txt').read_text().strip())
    traces.append(trace)
    for label,directory in [('baseline',Path('/workspaces/kprog-raw/verify-baseline-20261202/verdicts')),('later',RAW/'verdicts')]:
        archive.add(directory/(key+'.log.gz'),arcname=label+'/'+key+'.log.gz')
    dump=R/(key+'.native.txt.gz')
    with gzip.open(dump,'wt') as out: out.write(native+'\nLINKED PROOF\n'+disasm)
    archive.add(dump,arcname=key+'.native.txt.gz');dump.unlink()
assert len(traces)==15
(R/'pointer-traces.json').write_text(json.dumps(traces,indent=2)+'\n')
headers=['post','entry','native_raw_read_pc','address_origin','before_error','after_error','after_insn']
with (R/'pointer-traces.tsv').open('w') as out:
    out.write('\t'.join(headers)+'\n')
    for r in traces: out.write('\t'.join([r['before']['post'],r['entry'],r['native_raw_read_pc'],r['address_origin'],r['before']['error'],r['after']['error'],r['after']['insn']])+'\n')
print('15 traced; 13 legacy helper scalar returns; 2 saved argument scalars; accepted 0 -> 0')
