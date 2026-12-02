# Scalar-push fix-forward continuation

The retained event_execve generation reached llc-18's 4096-byte BPF frame limit.
The linked native program has 2885 instructions and 4788 incoming analysis states.
Its read set retains 47 auxiliary cells, with no unknown read address. The five
unread aligned cells of perf_unwind_hotspot leave 30 auxiliary cells. The linked
native object hashes and complete offset sets are in read-cells.json.

analysis-parent.txt and analysis-source.patch identify the source used by this
read-only diagnostic. The read-set patch is committed as 5703027559. Its Tracee application check
loaded newly generated B for all 167 programs and retained all 17 acceptances.
The preceding scalar21 census and scalar22 helper-length trial continue in their
existing processes. Their complete receipts determine the next fix-forward step.

Raw diagnostic output: /workspaces/kprog-raw/verify-fix-scalar23-20261202/.

The event-window baseline is the complete scalar22 helper-length run. Its
program statuses remain a single run. Each generated request records the source
commit, source patch hash and bounds-compiler hash. The application check commits
before the remaining applications are generated outside the writer window.
