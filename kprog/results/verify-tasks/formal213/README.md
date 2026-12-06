formal213 migrates the exported memset store-preparation route and its guard extraction.

The route tracks the separate stack tag index assignment, with 22 preparation transitions and 40 execution transitions. Store execution receives the actual tag-index observation. All pre-existing theorem names are retained. Production code and application bytecode are unchanged.

Raw evidence: /workspaces/kprog-raw/formal213/. Focused builds precede the full kprog/formal make check. The inventory records application proof declarations and scoped witness counts.
