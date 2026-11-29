# Preserve original borrowed scalar consumers through LINK

The SAME accepted LINK51 Result and real allocator bindings preserve checked
loads of every other local at arbitrary offsets. Current header pointers
expose each actual borrowed pointee. All borrowed scalar fields exceptLR
retain their complete Option observation; LR is excluded because LINK writes
it to token88. SP and NZCV are preserved, including failure, undef, pointers
and arbitrary flag bytes. No successful read or one-bit flag interpretation
is added. The original source execution/resources remain in Result.
