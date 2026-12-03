# Prepared arm64 translation candidates

The scalar, helper-address and context-store edits are retained as sequential patches against the header commit named in snapshot.json. These patches have not been applied to production by this snapshot. Python and shell syntax checks and all three sequential in-memory transformations passed. Host value execution, B generation and stock-checker loads for these candidates remain pending the generator writer window. counts.tsv records retained baseline verdicts and zero new B loads.

The scalar candidate retains full aligned scalar stores in the existing local representative mechanism. It converts its internal validity tag back to scalar register provenance. Partial writes, stack release, modeled helper outputs, opaque helper outputs, direct alias stores and unknown-destination helper writes invalidate scalar copies. Invalidation uses the modeled stack extent. The value harness retains the B-only representation and uses a host C leaf store.

The address candidate retains arena address formation inside the existing stack-provenance branch. The context candidate maps native mark and tc_index writes to their corresponding public context fields after native-width truncation. Native P and the stock checker are unchanged.

Design: kprog/docs/design.md verification step specializes the faithful interpreter to P, compiles B, and submits B to the stock checker. Each production candidate is checked on affected requests and every request of its application before its source commit; remaining requests are checked after the writer window ends.

The inherited frame trial is recorded separately at ../../armfix1/continuation/frame/. Its five affected requests completed with zero gained, zero lost and zero missing verdicts, and its source hunk was removed. The scalar edit-script assertion and a disappeared queue process ended before B generation; their raw records are retained under the raw run archive.
