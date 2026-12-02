# Constant context displacement trial

The constant-displacement trial was generated from the parent in
context-trial-source.txt plus context-trial-applied.patch, with the binary
in context-trial-binary.txt. The constant/variable context checks passed.
inet_sock_set_state was refused at instruction 571, a raw 64-bit read
through R0 typed scalar. Its previous refusal was the modified context
pointer at instruction 89. The source hunk was removed inside its window.
context-trial-logs.tar keeps the verdict and complete log.
