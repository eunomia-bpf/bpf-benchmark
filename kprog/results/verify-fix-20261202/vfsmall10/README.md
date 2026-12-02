# Remaining small refusal groups, 2026-12-02

The retained BCC context-displacement trial reaches a later raw read present
in native P at PC 0x42e. bcc-native-read.json gives its source and instruction
correspondence. The trial remains refused. Its complete checker log is retained
under /workspaces/kprog-raw/verify-fix-small-20261202/vfsmall8/context-trial2/.

The two cgroup-SKB native entries read public __sk_buff offsets under the
current kernel sk_buff entry contract. They read 8 bytes at offset 168, where
the physical layout contains the 4-byte mark/reserved_tailroom union. The
physical sk field is at offset 24. skb-entry-abi.json records this correspondence;
native-identities.json identifies both frozen native objects. Their refusal
remains recorded. Correcting their native entry layout requires a P-side change.

The six B stack-frame refusals include five Tracee programs and event_execve.
The first affected program is kernel_write_magic_return, whose B is refused
at offset -520. The event_execve B has a maximum direct stack offset of 3504. stack-liveness.json
records the predecessor's compiler-product analysis. tagword.patch removes
volatile storage from the auxiliary tag words and retains it for pointer
representatives. The trial script generates the affected B and submits it to
the unchanged stock checker. A refusal restores the candidate before releasing
the generator lock. Acceptance continues through its application and all
recorded programs before a production commit. Raw outputs are written under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/.

The inherited scalar-loop change completed all 388 per-program checks and was
committed as 66570b3f89; its receipt is 178c9dc880. Its counts are OTel 6 to 7
of 14; Tracee 17 of 167; Tetragon 17 of 117; BCC 20 of 25; Cilium 33 of 64;
Katran 0 of 1. All 93 earlier accepted programs remain accepted, for 94 total.
The actual wide continuation used up to eight generation workers on CPUs 8-15
and two 2-vCPU, 4 GB guests with two concurrent loads each.

The auxiliary-tag-word trial completed on newly generated B from parent
8a5d801bda. kernel_write_magic_return remained refused at stack offset -520;
the maximum direct stack offset was 584. The candidate was removed inside its
window. tagword-result/ retains the source, patch, frame count, verdict and full
checker log. The next candidate uses ordinary named pointer representatives
and retains volatile tag words. It starts with the same small-frame program.

The local-pointer-only trial also remained refused at offset -520 with maximum
direct stack offset 584. pointer-result/ keeps its full records. The inlined
instruction binding still accesses these locals through void *volatile * and
the tag words through volatile __u64 *. Those aliases retain the qualified
accesses even when the local declarations are ordinary values. The next
candidate makes both the pointer declaration and its binding ordinary values.

The pointer-declaration-and-binding trial remained refused at stack offset
-536. Its maximum direct stack offset was 864. The candidate was removed;
pointer-consistent-result/ retains its new-B result and complete checker log.
The read-only offset-origin diagnostic uses the retained native proof object
to trace why the existing specialization enumerates every auxiliary stack cell.

The offset-origin trace identifies one unknown destination: native PC 0x2cbe,
mov [rsp + rdx + 0x100], rax. The retained native window shows its copy loop
and the existing clamp to 32 bytes. offset-origin.json retains all enumeration
causes. The next candidate uses ordinary pointer cells and tag words through
matching instruction bindings so their complete auxiliary state can scalarize.

The ordinary-pointer-and-tag binding candidate remained refused at offset -536;
its maximum direct stack offset was 872. It was removed, with full records in
ordinary-stack-result/. The next candidate retains auxiliary cells only where
a full-width stack read, POP, or RET can consume their facts. An unknown read
retains the complete destination set. Architectural byte accesses are preserved.
