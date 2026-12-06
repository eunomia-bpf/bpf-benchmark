from elftools.elf.elffile import ELFFile
import struct

def source_line(path, instruction):
    with open(path,'rb') as f:
        e=ELFFile(f);btf=e.get_section_by_name('.BTF').data()
        _,_,_,h,_,_,so,sl=struct.unpack_from('<HBBIIIII',btf)
        strings=btf[h+so:h+so+sl]
        def name(offset):return strings[offset:strings.index(b'\0',offset)].decode(errors='replace')
        ext=bytearray(e.get_section_by_name('.BTF.ext').data())
        symbols=e.get_section_by_name('.symtab')
        rel=e.get_section_by_name('.rel.BTF.ext')
        if rel:
            for r in rel.iter_relocations():
                off=r['r_offset'];v=struct.unpack_from('<I',ext,off)[0]
                struct.pack_into('<I',ext,off,v+symbols.get_symbol(r['r_info_sym'])['st_value'])
        _,_,_,h,_,_,lo,ll=struct.unpack_from('<HBBIIIII',ext)
        at=h+lo;end=at+ll;size=struct.unpack_from('<I',ext,at)[0];at+=4;matches=[]
        while at<end:
            sec,count=struct.unpack_from('<II',ext,at);at+=8
            for _ in range(count):
                offset,file,line,col=struct.unpack_from('<IIII',ext,at);at+=size
                if name(sec)!='.text' and offset//8<=instruction:
                    matches.append(dict(section=name(sec),instruction=offset//8,file=name(file),source=name(line),line=col>>10,column=col&1023))
        return max(matches,key=lambda x:x['instruction']) if matches else None
if __name__=='__main__':
    import json,sys
    print(json.dumps(source_line(sys.argv[1],int(sys.argv[2]))))
