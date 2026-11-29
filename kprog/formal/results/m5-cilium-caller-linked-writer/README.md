# Actual linked inline LINK writer prefix

The original SP-read, reg30/pointer/tag setup and guard proofs are now
parametric in the global environment. Their previous caller-only APIs
remain wrappers around the same primitive Clight transitions.

`Arm64CiliumCallerLinkedWriter.advance` composes the actual linked LR store
with these transitions in the actual linked global environment. From the
current local access rights it derives the unrestricted eager SP read,
reaches the original word/tag table stores in35 source steps, and retains
the exact after-memory, caller frame, permissions and allocation frontier.
The source pointer temporary contains token88; no physical native address
is substituted. No execution is transported from the earlier environment.

This is a local path starting at the original LINK site. Executing the
word/tag table stores, deriving site reachability from entry, binding the
loaded helper/GOT addresses, native initial bytes, and whole-state/program
correspondence remain M5 work. This result changes no context/provider
contract and assumes no callback purity. M6 follows completed M5/recount.

Complete logs and exact source snapshots stay in the raw proof directory;
validation.json and the public query record the actual completed checks.
