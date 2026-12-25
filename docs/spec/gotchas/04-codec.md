<!-- SPDX-License-Identifier: MIT -->

# Gotchas 4: AMBE codec calling

Part of [the gotchas](../gotchas.md): how entries are written, the status words and the other sections.

**4.1 Don't call the codec through inline assembly that assumes a stack frame.** The first entry calls did, and depended
on the unoptimized frame: at -Os DMR voice TX crashed the radio. Rule for new code: call the codec through a proper ABI
shim (explicit function pointers or a hand-written assembly veneer with declared clobbers), as
`platform/cortexm/hrc/codec_call.c` does. Radios: STM32 boards; MK22 and HR_C7000 likewise.

**4.3 De-interleave table error (arr2[12] = 45 should be 46).** One entry duplicated another, so bit 46 (the MSB of
the C1 Golay(23,12) codeword) was never written and the decoder ran on uninitialized stack; Golay hid it at the cost of
one of C1's three correctable errors. Rule: build the 72-bit AMBE+2 de-interleave from ETSI / mbelib and test that the
tables cover all 72 codeword bits exactly once. Radios: all.

**4.4 No memory clobber around the codec.** The codec call asm had no "memory" clobber; anything that modifies codec
buffers between calls (privacy XOR on the 49 parameter bits, between the second encode call and the ECC call) needs a
compiler barrier.
