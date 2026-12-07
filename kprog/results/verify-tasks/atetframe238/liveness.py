import sys,json,time,inspect,collections
from pathlib import Path
sys.path.insert(0,"/var/tmp/kprog-worktrees/kprog-atetframe238/kprog")
import verifier_shaping as v
s=Path("/var/tmp/kprog-tmp/atetframe237/captured-paired/arm64_qemu_corpus_19700101_000003_665543-post-BZEDvA/1-trusted_arm64.bpf.ordered.mir").read_text();doc=next(d for d in s.split("\n---\n") if "body:             |" in d)
code=inspect.getsource(v.reuse_frame_storage);marker="    neighbors=[0]*len(slots)"
injection="""    peaks=[]
    def weight(mask):
        return sum(sizes[slot] for slot in slots if bits[slot]&mask)
    for number,sequence in effects.items():
        live=after[number];peak=weight(live);mask=live
        for store,full,bit in reversed(sequence):
            live=(live & ~bit) if full else live if store else (live|bit)
            if weight(live)>peak:peak=weight(live);mask=live
        peaks.append(dict(block=number,bytes=peak,slots=[slot for slot in slots if bits[slot]&mask],source=blocks[number]['label']))
    peaks.sort(key=lambda r:-r['bytes'])
    Path('/workspaces/kprog-raw/atetframe238/live-frame-evidence.json').write_text(json.dumps(dict(eligible_slots=len(slots),eligible_bytes=sum(sizes[s] for s in slots),peak=peaks[:5]),indent=2)+chr(10))
    return document,[]
"""
code=code.replace(marker,injection+marker);ns=dict(v.__dict__);ns.update(Path=Path,json=json);exec(code,ns);ns["reuse_frame_storage"](doc,pack_halves=True);print("liveness evidence written")
