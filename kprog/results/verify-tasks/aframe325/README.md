# aframe325: numeric stack-base lifetime evidence

Tracee post-HZ4h1r remains 0/1; the recorded Tracee count remains 140/169. This receipt collects the completed aframe324 pipeline and traces the requested input value. No new bytecode generation or load ran.

Candidate a9f19c6664 with 3fce29ab4b produced a 528-byte frame and a 544-byte rounded chain. Its comparison with the predecessor bytecode is different; it remains unloaded under the 512-byte combined-stack bound. aframe324-completion.json, aframe324-generated-checks.json and aframe324-comparison.txt preserve those outputs.

input-origin.json records the final IR's entry numeric-SP definition, its native mapping and representative uses. The native read at P+0xcdc supplies a different source value. A later volatile input read is not established to equal the entry input, so the proposed replacement was not made. result.md records the exact continuation and retained refusal.

Production source and verification-tool source were unchanged by this task. The retained load was performed by aframe315 using its recorded verification source; this task issued no load.
