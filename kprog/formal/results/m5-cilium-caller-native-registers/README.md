# Actual caller native register relation

The original pure consumer Reads establish the existing Arm64Registers.Represents
relation. R0 uses its actual Clight context block and an explicit native block
origin, R30/R0 retain the original source tags, and scalar register words are
derived from original input slots. Native GPR materialization, SP origin, vector
halves and one-bit flags are explicit invocation matching contracts.

This derives a register relation from reached reads; it assumes no whole-state
relation. Native memory/permissions, control, history, loaded text/global binding
and whole-program refinement remain separate obligations.
