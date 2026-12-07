aframe313: generation in progress at candidate ed7bcfe68b3c43f4c98cc7b42cb8eff7d1b004f1.

Predecessor c13c0c6ac0 completed with frames 648/56 B, rounded chain 736 B, and stayed unloaded. No checker log or indexed verdict exists for that B. The earlier 44205744ae B remains refused at B21960 / P+0xcb0 after 5057 processed; its frames are 472/16 B and its rounded chain is 512 B.

The candidate retains c13c0c6ac0 source-origin selection and native helper provenance. It compacts the final private capture for fields with one dominating constant initialization and no later write. Mutable outputs, typed access widths, alignment, native operations and helper BTF prototypes are retained. Four fixtures cover mutable outputs, partial stores, multiple writes and escaped addresses; 64 input outputs agree. Applied diagnostically to the prior final IR, two immutable fields are removed and alignment leaves the capture at 128 B. New candidate frames are pending.

Named application counts before -> after so far: Tracee 140/169 -> 140/169; post-HZ4h1r 0/1 -> 0/1. Other applications retain their receipts; no census was run.

Driver PID 1629981; generation PID 1629983; expected finish 2026-12-07T14:40:00Z. Outputs: /workspaces/kprog-raw/aframe313/generated, new-frames.log, comparison.txt, generated-checks.json, completion.json, and conditional claim.json/indexed-verdict.json/vlog.txt/refusal-mapping.json. Driver log: /workspaces/kprog-raw/aframe313/driver.log. The detached follow-through compares with bsame, leaves a chain above 512 B unloaded, claims any changed eligible B, loads only a reserved B once, records its verdict, and lands on acceptance or saves and drops the candidate otherwise.

Exact next step: Read completion.json and followthrough.done once. If outputs are incomplete inspect driver.pid, generation.rc, pipeline.done and driver.log, then finish only the missing step. No indexed B is loaded twice. If rounded chain remains above 512 B, keep the generated B unloaded and use new-frames.log and capture-fields.json to select the remaining frame cost.
