// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input. 
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed, 
// the screen should be cleared.

// 做法：每一輪先看鍵盤決定顏色，再用指標 addr 把整個螢幕塗成那個顏色。

(MAIN)
  // color = 0（白）；有按鍵就改成 -1（黑，16 個像素全為 1）
  @color
  M=0
  @KBD
  D=M
  @START
  D;JEQ
  @color
  M=-1
(START)
  // addr = SCREEN
  @SCREEN
  D=A
  @addr
  M=D
(FILL)
  // RAM[addr] = color
  @color
  D=M
  @addr
  A=M
  M=D
  // addr = addr + 1
  @addr
  MD=M+1
  // if (addr < KBD) goto FILL（KBD 緊接在螢幕最後一格之後）
  @KBD
  D=D-A
  @FILL
  D;JLT
  // 整個螢幕塗完，回頭再看鍵盤
  @MAIN
  0;JMP
