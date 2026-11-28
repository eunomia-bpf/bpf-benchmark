# Initial caller tags and code-register observation

`Arm64CiliumCallerCodeRegisters.tag_not_code` checks the actual initial tags:
ABI1 for R0, RETURN10 for R30, and zero for the remaining registers. None is
CODE9. `registers` uses the actual consumer reads and the unchanged precise
invocation matches to derive the existing `Arm64CodeRegisters.Represents`
relation for any partial label map. SP, vectors and flags retain their full
original relations.

No source code token needs a fetched-instruction observation at this initial
point. This proof does not construct instruction addresses, assume identity
between labels and physical PCs, or prove that native text is loaded. Later
branches and CODE9 values still require their actual loaded-code evidence.

Batch validation and complete logs are in
`../m5-cilium-caller-linked-stack-code-entry/`. Exact source, raw logs and
receipts remain under `/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.
