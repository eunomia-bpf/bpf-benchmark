# Finite affine-loop continuation

The 14 named Tetragon requests remain 0/14 accepted. The inherited ordered-branch candidate, loop-local integer candidate and loop-local pointer candidate each finished at 0/14, with the stock checker reporting 16,777,217 processed instructions. Their source commits and per-request verdicts are in programs.tsv.

Current-master generation used 77f8f9e7e26a05ba370a1e41c66e858ad8c75e31. Its 14 changed B were compared with retained versions, then loaded once each using verification commit 12709b2088e6ff368612aff8789231424e74fb35. All 14 were refused at B30463: R2 is scalar at bpf_map_lookup_elem. Each processed 1,191,538 instructions with stack depth 472. The refusing helper belongs to the native call recorded in P-helper.txt. refusal-excerpt.txt retains its register state. This remains a B-side range/provenance problem.

The session loaded 42 newly generated B: 14 loop-local integer, 14 loop-local pointer and 14 current-master objects. The inherited ordered-branch run also completed. No accepted named request was lost. All application counts here cover the named requests, not a full application census.

The 63 retained direct-store cases are classified in direct-stores.tsv: Tracee 49 and Tetragon 14. The table records the native store, refusing B and observed private-frame reload. These are investigation locations; the native programs were preserved.

The reduced candidate 5a870e5aeba2a47b6f22a9b3066e4490f10dfc6b is saved as candidate.patch and /workspaces/kprog-raw/xscalar10/new-minimal.patch. It changes two production files by +175/-4. It removes the exploratory private-state and byte-loop transformations and retains defined integer identities, exact unsigned caps and equivalent ordered finite-loop exits. Seven loop-boundary, nine cap and four defined-bit cases passed; finite models cover 43,434 aligned paths and 174,250 cap inputs. Its B generation and stock loads remain pending, so no production change was landed.

Both task worktrees were saved and removed before their expiry. Their archives are /workspaces/kprog-raw/worktrees-saved/kprog-xscalar10-20261203T161455Z/ and /workspaces/kprog-raw/worktrees-saved/kprog-xscalar15-20261203T190908Z/. Raw B, comparisons, logs, source hashes and checks remain in /workspaces/kprog-raw/xscalar10/. No generation or load process from this session remains running.
