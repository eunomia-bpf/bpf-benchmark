# Arm64 bounded fill tails

Tracee named cohort: 0 accepted / 1 refused before and after. Candidate 27634f3c04 adds 15 and removes 9 production lines in the fill-tail implementation plus one freeze-open row. Its actual-function/reference comparison passes 130,160 cases. Generated B differs from the retained aframe73 B. One standard-checker load refuses B22324 after 16,777,217 instructions; main/helper frames remain 440/32 bytes, rounded chain 480 bytes. All eight candidate commits are saved; production remains unlanded. See result.md for the native instruction mapping and exact continuation.

Findings for copyhelper54: complete-word packed-tag access remains in the restored candidate. Replacing the two at-most-seven-step numeric fill tails with constant positions advances this request to native 0x32c0, a halfword load in the byte-copy path, while retaining the processing-bound verdict. The new B and its one load are retained independently of the earlier B16722 verdict.
