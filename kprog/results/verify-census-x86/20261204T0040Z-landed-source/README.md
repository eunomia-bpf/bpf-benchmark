# Landed-source audit of the 0040Z x86 census

The fixed population is the 385 requests in ../20261204T0040Z/verdicts.tsv. No B was generated or loaded. All prior verdicts and their original logs remain retained. requests.tsv assigns each request exactly one class and names its generation identity, accepted and later observed source commits, task receipt, verifier logs and index keys where indexed. vlog-summary.tsv gives the first one-line view of the 400 referenced logs.

The mixed historical acceptance count is 252. Of those, 16 have an accepted landed source followed by a refused landed-source B, and two have acceptance evidence only for an unlanded candidate. The remaining 234 have accepted landed-source B and no later observed refusal in this fixed receipt. This is a retained landed-source ledger count. It is not a verified acceptance count at one current source revision.

| Application | Mixed accepted before | Retained landed accepted | Observed master regressions | Candidate only | No retained acceptance |
|---|---:|---:|---:|---:|---:|
| bcc | 25 | 25 | 0 | 0 | 0 |
| cilium | 59 | 59 | 0 | 0 | 5 |
| katran | 1 | 1 | 0 | 0 | 0 |
| otel | 12 | 12 | 0 | 0 | 2 |
| tetragon | 64 | 50 | 14 | 0 | 52 |
| tracee | 91 | 87 | 2 | 2 | 74 |
| Total | 252 | 234 | 16 | 2 | 133 |

The three requested categories do not cover the 133 requests with no retained acceptance. A fourth historical category retains them. The stronger current-source requirement also needs a separate unresolved class: only 17 accepted requests have generated B at census source 3d0cdaec50ec9182a33c1f37ab4559f3e213627f (or equal source paths); 217 accepted landed-source requests have no equality or accepted-B evidence at that source. Fifteen of the 16 observed regressions were generated on predecessor master commits; only post-q5UtGl has its refused B at this census source. The original receipt itself labels predecessor generations and requests outside its selected refusal refresh. These missing observations cannot be supplied by record analysis. No acceptance or refusal at the current source is inferred from them.

The five disjoint classes are accepted-at-census-source (17), earlier-master-acceptance-current-unresolved (217), observed-master-regression (16), candidate-only-acceptance (2), and no-retained-acceptance (133). current-source-gaps.tsv records the 217 accepted requests and 15 observed regressions with no direct coverage of the census source. counts.tsv retains both the historical and source-coverage columns. audit.json names the census revision and the master revision examined; snapshot-to-master-paths.txt records their changed paths.

The fourteen Tetragon regressions have accepted source e38ac0620c46a28069e54e4dcbd9c1dc45b39d87. Their historical task identity and B/verdict hashes are checked against kprog/results/verify-tasks/xctxchain/programs.tsv. Their later refused sources and both logs are in regressions.tsv.

post-GGEWu5 and post-q5UtGl were generated as dirty round21 candidates based on 958b9cca080f96e43ed7847e0b514c3155013c21. The exact three-file candidate subsequently landed as a4c89340fb96c45b91243dc9539df5484e9298a9. The committed xhelparg11 receipt binds that candidate to the landed change; candidate-landing.tsv verifies every candidate patch new-blob identity against that commit. Their later refusal sources are retained separately. The base commit alone would not establish that their candidate source landed.

post-Kz5ys3 (pside/masked5) and post-O6Ccyo (xhelparg8/round17) have only unlanded accepted candidates in this fixed input. They are not counted. post-v5OkZx has clean census-source B canonically equal to its accepted candidate B; its retained acceptance therefore applies to the landed-source B. post-ByqAD8 has a later accepted B generated from a master commit, independently of the earlier off-master generation. accepted-B-comparisons.tsv preserves these comparisons.

The index snapshot is read under its shared lock and kept in vindex-snapshot.tsv.gz. Index absence never removes an existing committed task verdict, and an accepted index row for a different candidate does not establish a master-source acceptance. Original gen.json source_commit/source_diff and committed historical identity rows supply source provenance. Generation identities and source ancestry checks are retained. generation-source-transitions.json preserves the source identity change during the refused post-6o79DM generation; that dirty candidate is not used as master-source acceptance evidence. Source-path equality is conservative and its selected paths are in audit.json; no different source is assumed to produce equal B.

COMMON.md was backed up before adding the requested census-source rule. common-backup.txt names the PVC backup; common-added.txt contains the exact added line and common-sha256.json identifies both versions. No compiler, verifier, native P, loader or verification-tool source changed. There is no production or load-tool commit for this records-only task.

The exact current-source census remains blocked by missing generation/equality/verdict evidence for the requests in current-source-gaps.tsv and the predecessor-source refusals elsewhere in requests.tsv. Next step: the coordinator can assign a census refresh at one declared landed master revision, starting from those files and input-verdicts.tsv. Compare generated B with its retained B using bsame.py, retain identical verdicts, and use the shared claim/add protocol only for a changed B without an existing verdict. That is a separate generation/load step; this task authorizes records only. No background job or task PID remains.
