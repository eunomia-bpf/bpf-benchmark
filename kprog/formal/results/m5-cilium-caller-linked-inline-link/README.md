# Actual linked LINK LR store and native return address

`Arm64CiliumCallerLinkedInlineLink.begin_link` reconstructs the original four
LR-store steps directly in the actual linked global environment. It reuses
the original source AST and real allocated LR resource; it does not transport
an earlier caller-only or fourteen-word-fixture execution. The successful
store/readback of token88, caller frame, access map and frontier are derived.

`paired` combines that same source run with the imported native BL body.
The native instruction is the actual fetched, decoded BL at physical function
origin+84, with its resolved immediate explicit. It never assumes the
object's unresolved BL0 word was loaded unchanged. Native LR becomes
origin+88; the original source LR remains token88. The actual unrelocated
continuation word and preserved native program establish the corresponding
CODE9 fetched-label observation after the native step. No identity label map
or invented code address is used. Only the native-only BL lemmas are reused
from the existing library; its fixture source execution is not invoked.

This is a local four-step LR-prefix result at the original0x54 site, not an
entry-to-site reachability proof, complete pointer-table/word/tag LINK proof,
resolved-helper theorem or whole-program correspondence. Current native
invocation memory, physical text admission, GOT/helper relocations, remaining
source writer execution and control/history/whole-state obligations remain
M5 work, before O1/O2/O4 recount and M6. The captured source and historical
native artifact do not assert fidelity to a regenerated runtime image.

`validation.json`, `Query.lean` and complete compressed proof logs cover this
module and the native-code data module. Exact source snapshots, uncompressed
logs, inspection receipts and publication records remain under
`/workspaces/kprog-raw/formal/m5-cneg/20261122T123023Z`.

The first direct attempt required an explicit closed64-bit normalization of
84+4=88. Its complete422-byte log and source hash remain in stage1.log.gz
and stage1-failure.json; the proof-only fix changes no statement or premise.
