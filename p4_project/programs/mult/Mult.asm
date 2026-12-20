// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
// The algorithm is based on repetitive addition.

// 做法：R2 從 0 開始，把 R0 加進去 R1 次。
// 次數用變數 n 倒數，所以 R0、R1 不會被改到。

  // R2 = 0
  @R2
  M=0
  // n = R1
  @R1
  D=M
  @n
  M=D
(LOOP)
  // if (n == 0) goto END
  @n
  D=M
  @END
  D;JEQ
  // R2 = R2 + R0
  @R0
  D=M
  @R2
  M=D+M
  // n = n - 1
  @n
  M=M-1
  @LOOP
  0;JMP
(END)
  @END
  0;JMP
