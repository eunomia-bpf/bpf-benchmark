# Tetragon configured allocator binding

Candidate `21c6bd440b` binds the arm64 allocator premise to source-relative
map provenance and folds the measured full-address predicates. Its parent
`dec93c1916` restores the saved `98dacc53ed` transport stack. Both commits are
unlanded. The existing transitive source manifest identifies
arm64_target_configuration.py and arm64_target_contract.py; artifacts retain
image, configuration and contract identities. Request metadata supplies none
of these premises. TARGET=None selects generic lowering and changes the
source/cache identity. The configured input states the image/configuration
association explicitly; file digest checks do not reconstruct build history.
The target evidence and arithmetic lemmas remain in atetframe76.

Ten focused tests pass. The retained P has 3,125 instructions. Its nonnull
process_call_heap origin proves the configured high bit at P0x2fdc after
addition by eight and at P0x2fe4. Generated C contains one known ADDS flag set
and one folded bit-63 test. The configured target's image and configuration
hashes match the local files used by this generation. Cache-target-identity,
predicate-evidence, interval-transport and render-summary retain these checks.

The first commit attempt was rejected because trusted_service.py is a frozen
timing-path file. Its edit was removed before the successful production
commit. The final implementation uses the existing source manifest unchanged.

| Application | Scope | Accepted before | Accepted after |
| --- | --- | --- | --- |
| Tetragon | post-JJoagQ | 0/1 | 0/1 |
| Tetragon | retained frame group | 0/16 | 0/16 |

The scopes overlap. Other applications and the fourteen queued requests are
untouched. The atetframe79 generation comparison is same; it retains the B
verdict at 5d8324c98e049a00ae456673f9b3b2c090f46cec: refused at B33804,
702,715 processed, frame 504 B. Verification-tool source is
c65d03ba6587a59916d4e33853e8757c12664b10. This session makes zero claims and
loads and records no new checker verdict.

Generation PID 362755 runs one process group with a 6 GiB generation limit,
on CPUs 8-19. Completion PID 364709 compares the generated B with retained
atetframe79 B, saves the comparison, and saves/drops the task worktree.
Expected finish is approximately 2026-12-06 02:49 UTC. Outputs are
/workspaces/kprog-raw/atetframe81/{generate.log,generate.rc,
retained-comparison.txt,completion.rc,drop.log}, with B/artifacts under gen/.
The candidate does not land while the named request has no measured gain.

Next: read completion.rc, gen/.../gen.json and retained-comparison.txt. A same
B keeps its retained verdict without a load. For a different B, create its
request context using the retained guest verify-b identity and real inner-map
shapes, claim with vindex, and load once on the Spark guest path used by aregen.
Claim 0 retained and 3 busy require no load; claim 1 reserved permits its first
load, followed by add. Before loading, compare the Spark boot Image digest
with artifacts.allocator_target.image_sha256. Retain that identity with the
load. On gain restore dec93c1916 then 21c6bd440b in the continuation worktree,
land through wt.sh, then handle the fourteen still-refused requests. On a
refusal record the first instruction and measured cause with this B.
No implementation blocker remains; generation is active.
