from pathlib import Path
import bisect,json,re,struct,gzip
from elftools.elf.elffile import ELFFile
G=Path('/workspaces/kprog-raw/copyhelper62/gen-x86/x86_kvm_corpus_20261201_143829_608812-post-3EJcuD')
A=json.loads((G/'artifacts.json').read_text())
source=gzip.open(Path(__file__).with_name('generated.bpf.c.gz'),'rt').read().splitlines()
F=(G/'trusted_x86.bpf.o').open('rb');E=ELFFile(F)
b=E.get_section_by_name('.BTF').data();h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
x=E.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',x);p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',x,p)[0];p+=4;sections={}
while p<end:
 name,num=struct.unpack_from('<II',x,p);p+=8;records=[]
 for _ in range(num):
  off,file,line,col=struct.unpack_from('<IIII',x,p);p+=size;records.append(dict(B=off//8,file=st(file),text=st(line),line=col>>10))
 sections[st(name)]=records
main=next(s for s in sections if s!='.text');base=E.get_section_by_name(main).data_size//8
D=E.get_dwarf_info();inline=[]
def native(line):
 at=min(line,len(source));return next((v.strip() for v in reversed(source[max(0,at-160):at]) if re.search(r'/\* 0x[0-9a-f]+:',v)),None)
for cu in D.iter_CUs():
 lp=D.line_program_for_CU(cu);base_address=cu.get_top_DIE().attributes.get('DW_AT_low_pc');base_address=base_address.value if base_address else 0
 for die in cu.iter_DIEs():
  a=die.attributes
  if die.tag!='DW_TAG_inlined_subroutine' or 'DW_AT_call_line' not in a:continue
  ranges=[]
  if 'DW_AT_low_pc' in a and 'DW_AT_high_pc' in a:
   low=a['DW_AT_low_pc'].value;hi=a['DW_AT_high_pc'];ranges=[(low,hi.value if hi.form=='DW_FORM_addr' else low+hi.value)]
  elif 'DW_AT_ranges' in a:
   current=base_address
   for rr in D.range_lists().get_range_list_at_offset(a['DW_AT_ranges'].value,cu):
    if hasattr(rr,'base_address'):current=rr.base_address
    else:ranges.append((rr.begin_offset+(0 if rr.is_absolute else current),rr.end_offset+(0 if rr.is_absolute else current)))
  fileidx=a.get('DW_AT_call_file');file=lp['file_entry'][fileidx.value-1].name.decode(errors='replace') if fileidx else ''
  if file.endswith('.c'):
   line=a['DW_AT_call_line'].value;inline.append((ranges,file,line,native(line)))
def mapb(n):
 sec='.text' if n>=base else main;idx=n-base if n>=base else n;rows=sections[sec];i=bisect.bisect_right([v['B'] for v in rows],idx)-1;r=dict(rows[max(i,0)]);r.update(B=n)
 if r['file'].endswith('.c'):r['P']=native(r['line'])
 r['inline_calls']=[dict(file=f,line=l,P=pn) for ranges,f,l,pn in inline if any(lo<=idx*8<hi for lo,hi in ranges)]
 return r
if __name__=='__main__':print(json.dumps(mapb(137536)))
