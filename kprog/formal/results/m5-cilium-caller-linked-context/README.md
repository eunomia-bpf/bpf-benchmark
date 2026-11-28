# Context callbacks in the actual linked program

The original caller's 795-local allocation and initial temporary bindings
are justified in the linked environment. Actual linked symbol lookup
resolves the original context adapter. Its ABI composite lookup, size40
and data/data_end/cb offsets are checked against that environment.

Both original context call sites evaluate their exact pointer and integer
arguments. Each supplied actual linked-world callback outcome resumes its
saved caller and performs the real ABI pointer store. Store/readback,
other-block loads, caller frame, access and allocation frontier are retained.
These are actual linked executions; no old/new environment equality or
transported provider outcome is assumed. Existing original APIs stay intact.

The first direct check reached the default recursion limit when an actual
function-pointer lookup was used as a callable-function lookup. Stage2 makes
the pointer-zero conversion explicit, following the existing provider-call
proof. The complete failure log, receipt and original source hash remain;
the source execution, hypotheses and proof limits are unchanged.
