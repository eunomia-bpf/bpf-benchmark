# GPR declarations in the actual linked caller

The original source declarations, allocated word/tag bindings, concrete
memory-store witnesses and initialized-prefix predicates are reused.
Generic declaration-call, return and literal-zero lemmas execute those same
source bodies with the actual linked callee and GPR layout.

Each kind-6 outcome is an actual external call in the linked symbol
environment. Its trace, supplied heap and explicit local/caller frames feed
the same real word/tag stores. The R30 literal-zero branch needs no provider
outcome. No original-world execution trace or provider outcome is reused.

The first direct check missed qualification of two existing source
certificates in the call wrapper. Stage2 qualifies those same references;
the statements, execution semantics and proof limits stay unchanged. The
complete first failure log, receipt and immutable source hash are retained.
