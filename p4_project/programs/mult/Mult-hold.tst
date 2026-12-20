// 補測：執行後「不」還原 R0、R1，所以 R0、R1 被改掉就會比對失敗。
// 官方 Mult.tst 會先還原再輸出，抓不到這種錯誤。
// 每組跑完再多跑 1001 個週期，確認程式停在結尾迴圈，結果不再改變。

load Mult.asm,
output-file Mult-hold.out,
compare-to Mult-hold.cmp,
output-list RAM[0]%D2.6.2 RAM[1]%D2.6.2 RAM[2]%D2.6.2;

set PC 0, set RAM[0] 0, set RAM[1] 5, set RAM[2] -1;
repeat 85 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 5, set RAM[1] 0, set RAM[2] -1;
repeat 20 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 1, set RAM[1] 1, set RAM[2] -1;
repeat 33 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 6, set RAM[1] 7, set RAM[2] -1;
repeat 111 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 7, set RAM[1] 6, set RAM[2] -1;
repeat 98 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 181, set RAM[1] 181, set RAM[2] -1;
repeat 2373 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 32767, set RAM[1] 1, set RAM[2] -1;
repeat 33 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 1, set RAM[1] 32767, set RAM[2] -1;
repeat 425991 { ticktock; }
output;
repeat 1001 { ticktock; }
output;

set PC 0, set RAM[0] 2, set RAM[1] 16383, set RAM[2] -1;
repeat 212999 { ticktock; }
output;
repeat 1001 { ticktock; }
output;
