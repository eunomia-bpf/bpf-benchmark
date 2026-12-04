from pathlib import Path
import json,hashlib
W=Path('/var/tmp/kprog-worktrees/kprog-xframe');R=Path('/workspaces/kprog-raw/xframe21/lifetimes');R.mkdir(exist_ok=True)
P=Path('/workspaces/kprog-raw/xframe21');assert (P/'generate.exit').exists() and (P/'load.exit').exists()
p=W/'kprog/verifier_range_shaping.h';s=p.read_text();assert s.count('void *volatile X86_SIM_L_SV_PTR(I)=0;')==1;s=s.replace('void *volatile X86_SIM_L_SV_PTR(I)=0;','void *volatile X86_SIM_L_SV_PTR(I);')
a='''/* Pass 2: invalidation assigns the same empty cell for every incoming tag.
 * Scalar-tagged cells already have a zero representative. Assigning that
 * value again keeps their invariant without a separate tag-dispatch path. */
#define X86_SIM_L_SV_CLEAR_ONE(I) \
    do { X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); \
         X86_SIM_L_SV_PTR(I)=0; } while(0);'''
b='''/* Inactive representatives are not read. A save writes the representative
 * before its tag, so invalidation ends its lifetime by clearing the tag. */
#define X86_SIM_L_SV_CLEAR_ONE(I) \
    do { X86_SIM_L_SV_TAG_SET(I, X86_SIM_TAG_SCALAR); } while(0);'''
assert a in s;s=s.replace(a, '#ifdef X86_SIM_STACK_VALUE_WORDS\n'+b+'\n#else\n'+a+'\n#endif');p.write_text(s)
p=W/'kprog/verifier_shaping.py';s=p.read_text();a="""        head = document.split('body:             |', 1)[0]
        slots = {int(i): (int(n), int(a)) for i, n, a in re.findall(""";b="""        document, reused = reuse_frame_storage(document)
        if normalizations is not None and reused:
            normalizations.append(dict(document=index, reused_frame_cells=reused))
        head = document.split('body:             |', 1)[0]
        slots = {int(i): (int(n), int(a)) for i, n, a in re.findall(""";assert s.count(a)==1;s=s.replace(a,b);p.write_text(s)
(R/'pilots.tsv').write_bytes((P/'pilots.tsv').read_bytes())
for name in ['generate.sh','load-pilots.py','frame-watch.py','reuse-probe.py','host-checks.sh']:
 s=(P/name).read_text().replace('/workspaces/kprog-raw/xframe21','/workspaces/kprog-raw/xframe21/lifetimes').replace('/var/tmp/kprog-tmp/xframe21','/var/tmp/kprog-tmp/xframe21/lifetimes');(R/name).write_text(s)
(R/'source-sha256.json').write_text(json.dumps({str(p.relative_to(W)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [W/'kprog/verifier_range_shaping.h',W/'kprog/x86/x86_sim_inline.h',W/'kprog/verifier_shaping.py']},indent=2))
print(str(R))
