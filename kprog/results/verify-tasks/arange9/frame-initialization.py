from pathlib import Path
import inspect,sys,json,re
sys.path.insert(0,'/var/tmp/kprog-worktrees/kprog-arange7/kprog');import verifier_shaping as v
s=Path('/var/tmp/kprog-tmp/arange9-source/frame.before.mir').read_text();docs=s.split('\n---\n');document=next(d for d in docs if 'body:             |' in d)
source=inspect.getsource(v.reuse_frame_storage).replace('def reuse_frame_storage(', 'def inspect_frame_storage(')
source=source.replace('    while unknown:\n','    stats["unknown_slots"] = [slot for slot,bit in bits.items() if unknown & bit]\n    stats["eligible_slots"] = slots\n    while unknown:\n')
source=source.replace('    return head+\'body:             |\'+body,changed','    stats["reused"] = changed\n    return head+\'body:             |\'+body,changed')
ns=dict(v.__dict__,stats={});exec(source,ns);ns['inspect_frame_storage'](document);stats=ns['stats'];Path('/workspaces/kprog-raw/arange8/frame-initialization.json').write_text(json.dumps(stats,indent=2)+'\n');print({k:len(x) for k,x in stats.items()});print('unknown',stats.get('unknown_slots'))
