// This file is part of www.nand2tetris.org
// and the book "The Elements of Computing Systems"
// by Nisan and Schocken, MIT Press.
// File name: projects/4/Fill.asm

// Runs an infinite loop that listens to the keyboard input.
// When a key is pressed (any key), the program blackens the screen,
// i.e. writes "black" in every pixel. When no key is pressed,
// the screen should be cleared.

// 功能：监听键盘，有按键 → 全屏黑；无按键 → 全屏白
// 使用 R13 = 屏幕写入指针，R14 = 计数器
// 避免使用 R0-R4（系统寄存器），结构清晰无闪烁

(LOOP)
    // 1. 检查键盘输入
    @KBD
    D=M             // D = 键盘值
    @SET_BLACK
    D;JNE           // 有按键（非0）→ 涂黑
    @SET_WHITE
    0;JMP           // 无按键 → 涂白（无条件跳转，避免冗余判断）

(SET_WHITE)
    @8192
    D=A
    @R14            // R14 = 计数器（8192次）
    M=D
    @SCREEN
    D=A
    @R13            // R13 = 屏幕指针，从 SCREEN 开始
    M=D
    @WHITE_LOOP
    0;JMP

(SET_BLACK)
    @8192
    D=A
    @R14
    M=D
    @SCREEN
    D=A
    @R13
    M=D
    @BLACK_LOOP
    0;JMP

(WHITE_LOOP)
    @R14
    D=M
    @LOOP           // 写完立即返回监听，避免重复初始化和闪烁
    D;JEQ
    @R13
    A=M
    M=0             // 写入白色（0）
    @R13
    M=M+1           // 指针前进
    @R14
    M=M-1           // 计数器减1
    @WHITE_LOOP
    0;JMP

(BLACK_LOOP)
    @R14
    D=M
    @LOOP           // 写完立即返回监听
    D;JEQ
    @R13
    A=M
    M=-1            // 写入黑色（-1 = 0xFFFF）
    @R13
    M=M+1
    @R14
    M=M-1
    @BLACK_LOOP
    0;JMP
