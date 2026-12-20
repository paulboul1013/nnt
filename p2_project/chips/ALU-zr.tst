// 補充測試（非官方）：官方 ALU 測試抓不到「zr 只檢查低 8 位元」的錯誤。
// 控制位元 001100 讓 out = x，再檢查 zr 與 ng。
load ALU.hdl,
output-file ALU-zr.out,
compare-to ALU-zr.cmp,
output-list x%B1.16.1 out%B1.16.1 zr ng;

set y 0, set zx 0, set nx 0, set zy 1, set ny 1, set f 0, set no 0;
set x 0, eval, output;
set x 1, eval, output;
set x 128, eval, output;
set x 255, eval, output;
set x 256, eval, output;
set x 4096, eval, output;
set x -32768, eval, output;
set x -256, eval, output;
set x -1, eval, output;
