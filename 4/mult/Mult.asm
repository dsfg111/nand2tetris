// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Mult.asm

// Multiplies R0 and R1 and stores the result in R2.
// (R0, R1, R2 refer to RAM[0], RAM[1], and RAM[2], respectively.)
// The algorithm is based on repetitive addition.

// 初始R2=0
@2
M=0
// 将R1复制到R3
@1
D=M
@3
M=D
// 循环直到R3的数为0
(LOOP)
@3
D=M
// 如果R3为0跳转到结束
@END
D;JEQ
// R3计数器减一
@3
M=M-1
// R2加一次R0的数
@0
D=M
@2
M=D+M
// 跳转到循环开始
@LOOP
0;JMP
// 结束
(END)
