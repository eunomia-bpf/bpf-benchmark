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

The event_execve B stack representation remains open. stack-liveness.json
records the predecessor's compiler-product analysis. tagword.patch removes
volatile storage from the auxiliary tag words and retains it for pointer
representatives. The trial script generates the affected B and submits it to
the unchanged stock checker. A refusal restores the candidate before releasing
the generator lock. Acceptance continues through its application and all
recorded programs before a production commit. Raw outputs are written under
/workspaces/kprog-raw/verify-fix-small-20261202/vfsmall10/.
