"""Keep generation diagnostics on persistent storage and retain frame headers."""
import json,os,re
from pathlib import Path
_raw=Path('/workspaces/kprog-raw/xframe194/live')
_scratch=Path('/var/tmp/kprog-tmp/xframe194')
_open=Path.open
_unlink=Path.unlink

def _persistent_open(self,mode='r',*args,**kwargs):
    if any(c in mode for c in 'wax+') and self.is_relative_to(_scratch) and (
            self.suffix in ('.log','.jsonl') or self.name.endswith(('.lowering.json','.frame-choice.json'))):
        target=_raw/self.relative_to(_scratch)
        target.parent.mkdir(parents=True,exist_ok=True)
        if not self.exists() and not self.is_symlink():
            self.symlink_to(target)
    return _open(self,mode,*args,**kwargs)

def _retain_frame_header(self,*args,**kwargs):
    if self.name.endswith('.frame.mir') and self.is_relative_to(_scratch) and self.exists():
        headers=[];capture=False
        with _open(self) as stream:
            for line in stream:
                if line.startswith(('name:','  stackSize:','stack:','fixedStack:')):
                    headers.append(line.rstrip());capture=line.startswith(('stack:','fixedStack:'))
                elif capture:
                    if line.startswith('body:'):capture=False
                    elif line.startswith('  '):headers.append(line.rstrip())
                    else:capture=False
        target=_raw/self.relative_to(_scratch)
        target=target.with_suffix('.header.json');target.parent.mkdir(parents=True,exist_ok=True)
        with _open(target,'w') as out:json.dump(headers,out,indent=2)
    return _unlink(self,*args,**kwargs)
Path.open=_persistent_open
Path.unlink=_retain_frame_header

_write_text=Path.write_text
def _capture_source(self,data,*args,**kwargs):
    result=_write_text(self,data,*args,**kwargs)
    if self.name.endswith('.bpf.c') and self.is_relative_to(_scratch):
        lines=data.splitlines();wanted=[];pc=None
        for number,line in enumerate(lines,1):
            match=re.fullmatch(r'x86_l_([0-9a-f]+):',line)
            if match: pc=int(match.group(1),16)
            if (pc in (0x13cb,0x143b,0x1446,0x1449,0x144d) or 'X86_OP_CALL_MEMSET_REG' in line) and len(wanted)<100:
                wanted.append(dict(line=number,text=line,P=hex(pc) if pc is not None else None,previous=lines[max(0,number-5):number]))
        if wanted:
            target=_raw/'native-copy-source.json'
            with _open(target,'w') as stream:json.dump(dict(source=str(self),P='0x1449',lines=wanted),stream,indent=2)
    return result
Path.write_text=_capture_source
