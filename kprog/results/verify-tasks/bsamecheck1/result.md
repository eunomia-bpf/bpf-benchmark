Completed the 2026-12-07 printed-result comparison audit: 53 distinct pairs, 34 same, six different, 13 with missing objects. All six different pairs have indexed refusals (four keys); their claims returned retained (0). Zero generations, reserved keys, guest loads, production changes or worktrees. The named xtetlimit173/174 predecessor and atetframe293/295/309 decisions all replay same.

Counts before -> after for the audited 23 request ids: Tetragon 0/10 -> 0/10; Tracee 7/13 -> 7/13; BCC/Cilium/Katran/OTel each 0/0 -> 0/0. These include copied census records and are not full application census counts.

Current differing B retain these verdicts: 50d248947f refused (vlog B18619, processed absent); f6687ceabd refused (B17563, 1,805,502 processed); 30582e4bc4 refused (B329015, 16,777,217); 8f4c0461a7 refused (B12296, 8,034,479). The f6687ceabd missed first load was already completed by xtetlimit177. Other current differences occur at paths used by earlier candidates or a baseline diagnostic and already have their own indexed first loads. Earlier records remain unchanged.

Receipt: kprog/results/verify-tasks/bsamecheck1/{README.md,pairs.tsv,audit.json,counts.tsv,identity.json}. Raw discovery, comparison stdout, contexts, claims and vlog summaries: /workspaces/kprog-raw/bsamecheck1/.

Exact next step: coordinator continues the measured compiler causes on fresh task source; none of these B needs another load. To resolve missing historical comparisons, recover only the 13 named old objects from retained archives, then compare without regeneration. Blocker: those historical objects are absent at recorded paths. No background jobs remain.
