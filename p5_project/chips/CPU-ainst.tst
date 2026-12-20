// Supplementary test (not official): an A-instruction must only change A.
// CPU.tst, ComputerAdd and ComputerMax all pass even if A-instructions overwrite D.
// Each @value below would be a "store D", "store M" or "jump" if read as a C-instruction.
load CPU.hdl,
output-file CPU-ainst.out,
compare-to CPU-ainst.cmp,
output-list time%S1.4.1 instruction%B0.16.0 writeM%B3.1.2 addressM%D1.5.1 pc%D1.5.1 DRegister[]%D1.6.1;

set instruction %B0000000000000001, // @1
tick, output, tock, output;
set instruction %B1110110000010000, // D=A
tick, output, tock, output;
set instruction %B0000000000000010, // @2
tick, output, tock, output;
set instruction %B0000000000010000, // @16   bit 4 = "store D"
tick, output, tock, output;
set instruction %B0000000000001000, // @8    bit 3 = "store M"
tick, output, tock, output;
set instruction %B0000000000000111, // @7    bits 0-2 = "JMP"
tick, output, tock, output;
set instruction %B0111111111111111, // @32767
tick, output, tock, output;
