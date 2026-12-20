// Supplementary test (not official): writing to the keyboard address must change nothing.
// Memory.tst never writes there. Do not press any key while it runs.
load Memory.hdl,
output-file Memory-kbd.out,
compare-to Memory-kbd.cmp,
output-list in%D1.6.1 load%B2.1.2 address%X1.5.1 out%D1.6.1;

set load 1,
set in 111, set address 0,     tick, tock, output; // RAM[0]
set in 222, set address 8192,  tick, tock, output; // RAM[0x2000]
set in 333, set address 16384, tick, tock, output; // Screen[0]
set in 999, set address 24576, tick, tock, output; // keyboard: ignored
set load 0,
set address 0,     eval, output;
set address 8192,  eval, output;
set address 16384, eval, output;
set address 24576, eval, output;
