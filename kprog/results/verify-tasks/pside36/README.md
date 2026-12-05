# Retained boot-evidence closure

The assigned boot-evidence step is complete. The four Tracee requests keep
their retained refusals as unresolved source-to-runtime proof obligations.
Named-cohort acceptance is x86 0/2 to 0/2 and arm64 0/2 to 0/2. Family
88-parser remains open; the ledger stays 6 proved, 9 open, 0 failing.

The complete retained arm64 input archive has 21 members and the result
archive has six. Their manifests, both verdict-directory inventories,
request contexts, generation metadata, auxiliary pside9b records and the
historical load scripts were inspected. The archived guest loader matches
the recorded verification source, 508fd438b146880fc4b7de0b44b8087745cb7257.
The arm64 identity records an image digest and host. Its image digest agrees
with the retained boot Image. The guest transcript records module loading,
two checker loads and shutdown. It captures no attachment enumeration,
per-socket callback state, module registration/filter inventory or runtime
header-reference/publication history. The x86 retained log and historical
launcher likewise supply no such inventory. An insmod command supplies no
complete registration-state inventory.

Five retained kernel build/boot binaries match their predecessor digests.
The predecessor's derived x86 boot ELF under /var/tmp is absent; its recorded
metadata remains in the retained provenance JSON. No claim of a new x86
boot-byte comparison or complete source-build identity is made. All sixteen
retained P/B/context/log digests match, and read-only shared-index lookups
return the four original refusals.

The source-level composition preserves the same dependency boundary:

- The parser reads psock->progs.stream_parser dynamically at skmsg.c:1150
  and invokes it at 1153. sock_map.c:221-305 reads and installs parser and
  verdict bindings from map program state.
- Saved socket callbacks and the parser abort default dispatch indirectly;
  local initialization identifies defaults without identifying every active
  or inherited binding at the retained boot. kfunc registration also uses
  owner/hook state.
- pside34's parser-interior-reference argument covers bookkeeping reuse,
  and its skb-dynptr argument covers packet-data routes. Those local facts
  supply no identity, lifetime or publication proof for every independent
  reference held by dynamically selected programs or callbacks.

Consequently no source-level universal exclusion has been established that
closes the three missing premises. This records a proof gap, with no new
semantic failing history asserted. The offset-168 word has no established
same-byte socket-pointer invariant suitable for a compiler type fact.

P still reads offset 168 and passes that word to bpf_sk_fullsock after its
checks. The retained B from 546f11a2606df9668d100723e8162be6c2b94dba still has
scalar R1 at x86 B67 and arm64 B106. evidence.json contains exact P and B
instruction excerpts, checker state, artifact digests, archive manifests,
source ranges and the three unresolved obligations. Each verdict remains
with its B and generating commit.

Production changes, generation, loads and claims are zero. The unchanged
task worktree is removed with wt.sh drop. Raw evidence and the collector
are /workspaces/kprog-raw/pside36/{audit.py,evidence.json,summary.json}; their
digests are in the committed evidence. No background job remains.
