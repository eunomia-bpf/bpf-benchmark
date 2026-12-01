# Cilium packet-bound patterns (2026-12-01)

One-shot verification task: retained ARM check4 (39 packet-offset refusals)
and x86 stopped check152127 (45). No root build, guest or target execution.

## Saved context at an entry headlen guard

The recorded Cilium cil_from_container producer copies X0 to X19, loads
len/data_len through X0 and loads data through X19. The previous ARM guard
recognizer rejected that successful data load. It now tracks only proven
full-width MOV context aliases, kills aliases on writes, and rejects context
writeback. The existing no-call, no-external-store, no-alternate-entry prefix
restriction and original unsigned scalar test remain. The checked pointer is
still the pointer installed in the simulator register used by the packet read.

check_patterns.py passes 14 checks, including narrow/unknown/overwritten alias,
context writeback, incoming edges, pre-guard helper/store and wrong fields.
It renders a slice from the actual cil_from_container input and compiles it
offline to BPF. The BPF contains the public data_end read and guarded packet
access; no B was loaded. Full-entry matcher admission rises from 1 to 2 of
61 explicit-symbol Cilium entries (tail_handle_arp and cil_from_container).
This is pattern coverage, not proof that 2 full historical requests now pass.

The fix changes only the ARM generator. Shared and x86 generator behavior
remains unchanged. Current accepted e91 root/export and native P stay intact.
Remaining classes include guards after helpers, nonadjacent/dynamic headlen
tests and computed end-pointer comparisons; their retained-input census is
recorded separately as it becomes available.

## Retained refusal census

census.json/census.tsv retain all 39 ARM check4 and 45 x86 check152127
source IDs, tags, verifier tails and input hashes. All are TC programs.
The initial native-shape scan finds constant-headlen guards before calls
among candidate inputs for 8/6 ARM/x86 refusal rows and after calls for
16/17 rows. These memberships overlap; they are not counts of repaired B.
Fifteen/twenty rows have no adjacent LDP/SUB/CMP pattern in the explicit
manifest candidates; six rows on each ISA have no explicit manifest symbol.

The source IDs and tags identify the exact historical refusals. Current
manifest matching by its exact program field leaves 21 ARM and 24 x86 rows
with multiple candidate objects or unresolved manifest rows. We retain those
ambiguities instead of treating truncated names as exact request identities.
The ARM native candidates describe common Cilium source shapes; they do not
establish the instruction layout of the historical x86 P. Full lost post
request/native inputs are still needed to disambiguate those rows.

## Computed SKB packet end, including fresh post-call revalidation

cil_to_netdev's native sequence forms headlen in W9 from len/data_len,
then X9 = X8(data) + X9(headlen), and compares a header pointer through
other registers against that computed end. The common IR pass now expresses
that same endpoint as the public data_end field. This preserves the endpoint
value on the frozen valid-SKB contract; it adds no packet length assumption.

The rule requires the data capture and both 32-bit headlen field captures to
be current on every predecessor path. Unknown calls/writes between captures
and the addition decline the rewrite; fresh captures after a call can match.
Signed extensions, wrong fields/context and XDP sections remain unchanged.
Both operand orders and frozen register aliases are supported. This rule is
needed for the same SKB source expression on both ISAs; other shared behavior
is unchanged. No per-program selection or new runtime option is added.

check_packet_ends.py passes 15 offline IR cases (5 positive, 10 negative),
including a mutation on only one predecessor. The canonical host packet-bounds
compiler was rebuilt with its existing CMake target; the ARM root, export and
packaged ARM compiler were not rebuilt or changed. This is IR/compiler
validation, not a full historical request or stock-verifier pass.

## Wide-register / software-flags headlen predicates

The actual cil_from_container slice, rendered without the entry fast rule,
compiles its native unsigned guard to sub i64, and with 4294967294,
and icmp ugt against 13. The old common pass lowered zero length predicates:
it required a bare i32 subtraction. The same actual slice now lowers one.

The common rule recognizes the u32 SKB fields carried in wide simulator
registers. Exact computed endpoints may unwrap the full low-u32 mask;
a mask that clears any required low bit is not an exact endpoint. For an
unsigned lower-bound predicate, constant bit clearing can only reduce headlen,
so an accepted masked bound also bounds the unmasked span. The original
masked predicate remains a conjunct; it is not replaced by an unmasked test.
Unknown masks, signed masked predicates, wrong fields/context and stale
captures do not acquire this fact. The valid frozen SKB contract supplies
the u32 len/data_len relation, as in the existing headlen lowering.

check_register_spans.py records the actual before=0/after=1 regression and
18 synthetic cases (9 positive, 9 negative), including fresh post-helper
captures versus stale values. The endpoint suite now has 18 cases (7 positive,
11 negative), including wide/u32-masked endpoints and rejection of an end
whose low bit was cleared. Boundary checks retain the exact native predicate.

These common headlen representations occur in both ISA generation paths;
x86 changes are confined to this same packet-bound pattern. No x86 target
program, kernel, guest, benchmark or verifier was executed. Only the canonical
host offline IR utility was rebuilt. No root/export/native P was changed.
No full historical request or new stock-verifier acceptance is claimed.

## Packet-preserving helper calls

The existing freshness walk treated map_lookup_elem's map-internal effects
as a possible SKB mutation. It now recognizes that helper only after the
existing schema pass has verified the readonly, noncapturing key contract.
The helper cannot mutate SKB fields or invalidate packet pointers. Captured
range identities may therefore survive it without adding a new check.

The frozen kernel's net/core/filter.c bpf_helper_changes_pkt_data (line 8099)
excludes map lookup and explicitly includes skb_pull_data, skb_store_bytes
and tail_call. The endpoint suite now has 22 cases: 8 positive and 14 negative.
It admits the lookup case and retains barriers for all three packet-changing
or transferring helpers, as well as unknown writes/calls. Fresh captures
after a mutator continue to match; prior captures are never carried across it.

The expanded census includes nonadjacent register headlen and computed-end
comparison shapes. Candidate memberships: ARM 27 constant, 4 register-threshold,
12 computed-end-comparison; x86 historical row candidates 28/9/18. Overlap and
21/24 ambiguous-or-unresolved row identities remain explicit. Linear listing
facts are diagnostic only, never generator admission rules or CFG proofs.
No direct public data_end +80 read was observed in the retained failure-prefix
traces on either ISA; those traces do not cover every path in the whole B.

## CB bookkeeping between packet captures and use

The tail_ipv4_policy native prefix compares headlen with 34, then writes
four and eight bytes of CB state before using the packet pointer. The common
freshness walk previously recognized only the four-byte byte-store template.
It now recognizes the same exact simulator template for 1/2/4/8-byte stores
when every written byte stays inside this entry context's public CB array.
Other contexts, crossing writes, packet-field writes, changed shifts and
unsupported widths remain mutation barriers. This preserves packet facts
across the same source bookkeeping on both ISAs without changing native P.

The actual native slice lowers one headlen predicate and unifies one data
reload. The endpoint suite passes 33 cases (13 positive, 20 negative), with
explicit live-reload assertions for the CB cases. The 18 register-span and
14 entry-pattern checks also pass. These are offline generation/IR checks;
no historical full-request acceptance, guest, target or performance result is
claimed. Build output stays in the canonical host compiler directory.

The refusal census now follows non-flag-setting instructions between CMP
and its conditional branch, and excludes manifest candidates with a different
program type. Candidate memberships become ARM 29 constant / 4 register /
12 computed-end comparisons, and x86 30 / 9 / 18. The 39/45 historical refusal
rows and 21/24 ambiguous-or-unresolved identities are unchanged. These counts
overlap and are not repaired-program counts.

## Register-valued header lengths

cil_to_netdev loads __config_eth_header_length as a byte and compares the
captured headlen against that register (native 0xc9e4; repeated at 0xca40).
The common pass previously skipped every nonconstant threshold. It now
exposes data + threshold <= data_end for fresh unsigned headlen guards whose
threshold, including a strict-comparison increment, is proven below 64 KiB.
This uses LLVM known bits rather than a guessed config value. The exact
scalar predicate remains live. Unknown/large thresholds, signed/equality
tests, stale fields, wrong contexts and non-SKB sections are unchanged.

These config loads include the private unspecified-input marker. The
freshness walk now accepts only its exact existing ABI word, constraints,
result type and register. It preserves packet state. Other private kinds,
wrong ABI words and wrong output registers remain barriers. No marker,
helper, native P, runtime or loader behavior changes.

The actual native prefix changes from zero to one lowered predicate and
compiles offline to BPF containing the public data_end load and pointer
comparison. The test retains the external config byte binding; it does not
replace that byte with 14. There are 21 synthetic cases (8 positive, 13
negative) and 864 scalar boundary-equivalence checks. All 33 preexisting
endpoint fixtures produce byte-identical bitcode to 9282a832ff. CB and
register suites pass again. No B load or complete historical-request verdict
is claimed. Both ISAs use this same source headlen/config representation.

## Private native stack bookkeeping

The tail_ipv4_policy slice now also retains its real SP reservation and the
native unaligned/aligned stack stores at 0x8a80 and 0x8a88. Those operations
produce volatile private tag reads and writes to the offstack bytes. Before
this rule, that slice lowered zero predicates and unified zero data reloads;
afterward both counts are one. The earlier CB-only slice remains one/one.

The common freshness rule recognizes local stack objects and locally defined
globals in the simulators' existing .bss.kprog_stack section. Private volatile
reads and stores preserve the captured packet state. External arenas, other
sections and pointers possibly selecting the SKB remain barriers. Neither
simulator header nor stack representation is changed. Both ISA simulators
already use this private section.

The endpoint suite now passes 38 cases (15 positive, 23 negative), including
five private-arena provenance cases. The actual stack-inclusive regression,
21 dynamic-threshold cases, 18 register cases and CB-only regression pass.
The source range forms are Cilium's ctx_data_end = data + (len - data_len)
in bpf/include/bpf/ctx/skb.h and the data + tot_len <= data_end check in
bpf/lib/common.h. Stack and CB bookkeeping do not establish extra range;
they preserve the range established by those source checks.

Remaining work needs full-request replays: historical 39/45 refusal counts
have not been rerun, and 21/24 row identities still have multiple candidate
objects or unresolved symbols. Unknown packet-changing calls, tail-call
entry assumptions, field values merged from distinct captures, and unknown
or oversized register thresholds do not gain facts. No x86 performance,
root/export/package rebuild or target execution was performed here.

## Bytewise CB reads

Cilium reads CB bookkeeping back after the headlen guard. The simulator
reads 1/2/4/8 context bytes into two private outputs and joins them with
shifts. The common freshness walk now recognizes that exact template when
every byte lies inside the public CB array and the base is the entry context.
The read writes only its private outputs, so captured data/len/data_len
facts survive it, the inverse of the CB store rule. Other contexts, bytes
before or past the array, packet fields, changed shifts and unsupported widths
remain barriers. The endpoint suite passes 49 cases (20 positive, 29
negative), 11 of them new CB-read cases with live-reload assertions. The
register, dynamic and entry suites pass. Offline IR checks only; no B load.

## Fixed-displacement SKB reads (replay finding)

The stock-verifier replay of the image generator on the 135 Cilium programs of
one frozen check (x86, 1 sample) accepted 33 and refused 102, every refusal
'offset is outside of the packet'; none of the 47 earlier refusals changed.
Reading the full tail_ipv4_policy B showed why: its len/data_len reads are
`$0 = *(u32 *)($1 + 0)` on `inttoptr(ptrtoint(ctx)+disp)` (the simulator's
fixed-displacement template). The offline slices of the earlier rules used the
`$1 + $2` template, so the real entries lowered 0 predicates (packet-bounds
stderr: lowered=0 on all 60 retained x86 requests).

The headlen recognizer (`field`) now accepts that template and the
inttoptr/ptrtoint/add address form; the freshness walk accepts the same
read-only asm as non-mutating. Result on the 60 retained x86 bounds inputs,
with the image's packet-bounds against the new one: lowered predicates
0 of 60 entries before, 26 of 60 after (fixed-read-entry-counts.txt; the
full tail_ipv4_policy entry changes from 0 to 1 lowered predicate and 1
unified data reload). check_fixed_reads.py: 9 offline IR cases, 3 positive and
6 negative (wrong length/data_len offset, wrong width, other context, helper
and context store between read and compare); the old tool lowers 0 on the
positives. The five earlier suites pass unchanged. This is generation/IR
evidence; the stock-verifier replay of the new B needs an image carrying it.

## Expected effect at e7443c360b (offline generation, 60 + 60 Cilium entries)

head-e7443c360b-counts.tsv lists, per request, the packet-bounds counters of
the generator run from the working tree: predicates lowered, intervening
writes, packet data reloads unified (loads that now share the guarded data
pointer) and endpoints canonicalized. x86: 26 of 60 entries lower at least one
predicate (318 in total), 29 unify reloads. arm64, same 60 symbols with the
x86 request metadata as map context: 35 of 60 lower (329 in total), 31 unify.
The 13 entries accepted before lower nothing and need nothing. No verifier ran
on these B; the counts are the expected effect before an image carries them.

Entries without a lowered predicate, by first missing fact (x86 refusals of
the earlier replay, matched by symbol):
- 21 refusals, 8 symbols (cil_from_host, cil_from_netdev, cil_to_netdev,
  tail_handle_ipv4_from_host, tail_handle_ipv4_from_netdev,
  tail_handle_snat_fwd_ipv4, tail_nodeport_nat_egress_ipv4,
  tail_nodeport_nat_ingress_ipv4) read len/data_len and compare, but no
  compare matches the headlen rule. Two shapes in the verifier tails:
  (a) cil_from_host/cil_from_netdev/cil_to_netdev compare a threshold register
  that holds 14 (config load) against the headlen scalar; the load of the
  config word has no known bits in IR, so the register-threshold rule skips
  it; (b) tail_handle_snat_fwd_ipv4/tail_nodeport_nat_egress_ipv4 compare
  data+34 against a computed end pointer (R1=pkt(id=8, unbounded)) that is not
  the public data_end, so the endpoint canonicalization did not fire.
- 26 refusals with lowered > 0 (cil_from_container, cil_lxc_policy,
  cil_to_container, tail_handle_arp, tail_handle_ipv4, tail_handle_ipv4_cont,
  tail_ipv4_ct_egress/ingress, tail_ipv4_policy, tail_ipv4_to_endpoint,
  tail_no_service_ipv4, tail_nodeport_rev_dnat_ipv4) lower a predicate; whether
  the stock verifier now accepts them needs the replay with the new B.

## Config-word thresholds (cil_from_host, cil_from_netdev, cil_to_netdev)

P reads `__config_eth_header_length` from the application's `.rodata.config`
global: B loads it from the frozen read-only map (flags 0x480, RDONLY_PROG |
MMAPABLE) at a constant offset, so the stock verifier already knows the value
(verifier tails: `R3=14` against the headlen scalar). The generator cannot know
the value (the cache key carries map shapes, not contents), so the IR threshold
had no known bits and the register-threshold rule skipped it.

The bound now enters as `threshold & 0xffff` when the threshold's bits are
unknown. The masked extent never exceeds the threshold, so the fact stays
implied by the original predicate (which remains a conjunct), and the verifier
folds the mask on the load-time constant to 14. Known-bounded thresholds keep
the exact form. Result on the 60 retained x86 bounds inputs: entries with a
lowered predicate 26 -> 37 (config-threshold-entry-counts.txt: before, after
per request); cil_from_host, cil_from_netdev and cil_to_netdev lower 1 each.
check_config_threshold.py regenerates those three, tail_ipv4_policy and two
accepted guard-free entries from the retained requests; check_dynamic_spans.py
now has 22 cases (12 positive): too-large and unbounded thresholds lower with
the masked extent. No verifier run of the new B yet.
