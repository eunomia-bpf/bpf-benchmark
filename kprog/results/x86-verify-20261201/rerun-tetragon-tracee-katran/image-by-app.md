# Image each application of check pid 54961 ran with

The guest does not use the host docker tag. `corpus` links `/var/tmp/runtime.image.tar` to `.cache/container-images/x86_64-runner-runtime.image.tar` and `bpfrejit-install` loads that file into the guest's own docker at the start of every application's run. The host tag `bpf-benchmark/kprog:current` moved during the run (f7aca9da8481 until 04:12Z, 8e01cab36c4c from 05:04Z, 5c294ebf54af from 06:15Z, ec7a49bad10b from 07:39Z); the tar file decides.

The canonical tar was written once during this check: 2026-12-01T05:04:06Z, bytes 770512384, sha256 `9c115fa8026b1ebd8572361bc72cea53a0df2269f5447cdd852426833c5d3244`, which is the export recorded in the build receipt of image `sha256:8e01cab36c4c...` (master da3a0a1abc, `image-receipt.json`). Its mtime is unchanged at the time of writing (07:36Z, sha256 recomputed equal). Builds after 05:04Z wrote their tars elsewhere (`.cache/container-images/*.regen-*.image.tar`, removed afterwards) and did not touch the canonical file.

| App | Run | Guest started | Image from the tar |
|---|---|---|---|
| tetragon | `x86_kvm_corpus_20261201_051023_745586` (log `20261201T050909Z-check-tetragon_observer.log`) | 05:10Z | 8e01cab36c4c |
| tracee | `x86_kvm_corpus_20261201_055639_849710` (log `20261201T055523Z-check-tracee_monitor.log`) | 05:56Z | 8e01cab36c4c |
| katran | not started when written | | will load the same tar, 8e01cab36c4c |

The earlier aborted attempt (Tetragon, Katran; stopped 04:56Z and 05:00Z) ran image f7aca9da8481 from master a3601435bf and is not counted. The verification runs of the 06:2xZ and 07:4xZ replays used their own tars (5c294ebf54af, ec7a49bad10b) and are separate runs excluded from the tables.
