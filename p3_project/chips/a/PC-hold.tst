// Extra test, not part of nand2tetris.
// PC.tst checks "hold" only while out is 0, so a PC that clears
// itself when reset, load and inc are all 0 still passes it.

load PC.hdl,
output-file PC-hold.out,
compare-to PC-hold.cmp,
output-list time%S1.4.1 in%D1.6.1 reset%B2.1.2 load%B2.1.2 inc%B2.1.2 out%D1.6.1;

set in 100,
set reset 0,
set load 1,
set inc 0,
tick,
output;

tock,
output;

set in 7,
set reset 0,
set load 0,
set inc 0,
tick,
output;

tock,
output;

set in 7,
set reset 0,
set load 0,
set inc 1,
tick,
output;

tock,
output;

set in 7,
set reset 0,
set load 0,
set inc 0,
tick,
output;

tock,
output;

set in 7,
set reset 1,
set load 0,
set inc 0,
tick,
output;

tock,
output;

set in 7,
set reset 0,
set load 0,
set inc 0,
tick,
output;

tock,
output;
