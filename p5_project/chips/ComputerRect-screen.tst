// Supplementary test (not official): ComputerRect.tst never looks at the screen.
// Draws a 4-row rectangle, then checks the first words of rows 0-4 and the word to the right.
load Computer.hdl,
output-file ComputerRect-screen.out,
compare-to ComputerRect-screen.cmp,
output-list time%S1.4.1 RAM16K[0]%D1.6.1 Screen[0]%D1.6.1 Screen[1]%D1.6.1 Screen[32]%D1.6.1 Screen[64]%D1.6.1 Screen[96]%D1.6.1 Screen[128]%D1.6.1;

ROM32K load Rect.hack,
set RAM16K[0] 4,
output;
repeat 63 { tick, tock; }
output;
