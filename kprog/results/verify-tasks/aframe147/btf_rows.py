import struct
from pathlib import Path
from elftools.elf.elffile import ELFFile
def rows(obj):
    with Path(obj).open('rb') as f:
        elf=ELFFile(f);b=elf.get_section_by_name('.BTF').data()
        h=struct.unpack_from('<HBBIIIII',b);strings=b[h[3]+h[6]:h[3]+h[6]+h[7]]
        def st(i):return strings[i:strings.index(b'\0',i)].decode(errors='replace')
        e=elf.get_section_by_name('.BTF.ext').data();h=struct.unpack_from('<HBBIIIIIII',e)
        p=h[3]+h[6];end=p+h[7];size=struct.unpack_from('<I',e,p)[0];p+=4;result=[]
        while p<end:
            name,n=struct.unpack_from('<II',e,p);p+=8
            for _ in range(n):
                off,fil,txt,loc=struct.unpack_from('<IIII',e,p);p+=size
                if st(name)=='kprobe/trusted':result.append(dict(B=off//8,file=st(fil),text=st(txt),line=loc>>10,col=loc&1023))
        return result
if __name__=='__main__':
    import sys,json
    r=rows(sys.argv[1]);direct=[x for x in r if 'ARM64_SIM_L_STACK_WRITE(__a64_sp + 0x68' in x['text']]
    print(json.dumps(dict(rows=len(r),direct_rows=len(direct),examples=direct[:4])))
