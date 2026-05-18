import Code
from Parser import *
from collections import deque
from SymbolTable import *


def transACommand(line: str):
    """
    将A-指令翻译为二进制

    Args:
        line (str): A-指令
    """
    global RAMSymbolAdress

    a_symbol = symbol(line)
    # 判断符号是否是数字
    if a_symbol.isdigit():
        return f"{int(a_symbol):016b}"
    else:
        if contains(a_symbol):
            address = getAddress(a_symbol)
            return f"{int(address):016b}"
        else:
            RAMSymbolAdress += 1
            addEntry(a_symbol, RAMSymbolAdress)
            return f"{int(RAMSymbolAdress):016b}"


def transCCommand(line: str):
    """
    将C-指令翻译为二进制

    Args:
        line (str): C-指令
    """
    return ("111" +
           Code.comp(comp(line)) +
           Code.dest(dest(line)) +
           Code.jump(jump(line)))

RAMSymbolAdress = 15

# 文件名
filename = "Rect"

# 将文件每行存储到列表中，去除每行开头和结尾的空白字符
with open(filename+'.asm', 'r', encoding='utf-8') as f:
    fileContent = [line.strip() for line in f]

# 新建同名的输出二进制文件
outfile = open(filename+'.hack', 'w', encoding='utf-8')

# 第一遍读取阶段
# 将文件列表的内容复制到队列中
lines = deque(fileContent)
# 当前命令的ROM地址
ROMAddress = 0
# 只要还有命令，就执行翻译
while hasMoreCommands(lines):
    line = advance(lines)
    if isACommand(line) or isCCommand(line):
        ROMAddress += 1
    elif isLCommand(line):
        l_symbol = symbol(line)
        addEntry(l_symbol, ROMAddress)
    else:
        raise Exception("不是指令")

# 第二遍读取阶段
lines = deque(fileContent)
while hasMoreCommands(lines):
    line = advance(lines)
    if isACommand(line):
        result = transACommand(line)
        outfile.write(result + '\n')
    elif isCCommand(line):
        result = transCCommand(line)
        outfile.write(result + '\n')
    elif isLCommand:
        continue
    else:
        raise Exception("不是指令")

outfile.close()



