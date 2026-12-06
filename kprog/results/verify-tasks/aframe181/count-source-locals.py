from pathlib import Path
import re,collections,json
p=Path('/var/tmp/kprog-tmp/aframe171/nodebug/trusted_arm64.bpf.i');c=collections.Counter()
with p.open() as f:
 for line in f:
  c.update(re.findall(r"(?:__u64|__s64|__u32|__s32|__u16|__u8|int|unsigned|void\s*\*)\s+(__a64_[A-Za-z_0-9]+)\b",line))
o={'input':str(p),'declarations':sum(c.values()),'largest':c.most_common(30)}
Path('/workspaces/kprog-raw/aframe181/source-locals.json').write_text(json.dumps(o,indent=2)+'\n')
print(json.dumps(o))
