from pathlib import Path
import struct,json
names=[line for line in Path('/proc/kallsyms').read_text().splitlines() if line.split()[2]=='do_check']
r=Path('/workspaces/kprog-raw/xlsframe99/diagnostic')
report={'symbols':names,'kernel':Path('/proc/version').read_text()}
try:
 addr=int(names[0].split()[0],16)
 with open('/proc/kcore','rb',buffering=0) as f:
  h=f.read(64);off=struct.unpack_from('<Q',h,32)[0];sz,num=struct.unpack_from('<HH',h,54);f.seek(off);heads=f.read(sz*num)
  for i in range(num):
   ty,flags,fo,va,pa,fs,ms,al=struct.unpack_from('<IIQQQQQQ',heads,i*sz)
   if ty==1 and va<=addr<va+fs:
    f.seek(fo+addr-va);code=f.read(0x550);(r/'runtime-do_check.bin').write_bytes(code);report['bytes']=len(code);break
except Exception as e:report['error']=str(e)
(r/'preflight.json').write_text(json.dumps(report,indent=2)+'\n')
