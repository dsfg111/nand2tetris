""" 在符号标签何数字地址之间建立关联 """

# 符号表：Hack 预定义符号 → RAM 地址（十进制）
symbolTable = {
    # 寄存器/指针
    "SP": 0,
    "LCL": 1,
    "ARG": 2,
    "THIS": 3,
    "THAT": 4,

    # R0 ~ R15 寄存器
    "R0": 0,
    "R1": 1,
    "R2": 2,
    "R3": 3,
    "R4": 4,
    "R5": 5,
    "R6": 6,
    "R7": 7,
    "R8": 8,
    "R9": 9,
    "R10": 10,
    "R11": 11,
    "R12": 12,
    "R13": 13,
    "R14": 14,
    "R15": 15,

    # I/O 设备内存映射
    "SCREEN": 16384,   # 屏幕显存起始地址
    "KBD": 24576       # 键盘输入寄存器地址
}

def addEntry(symbol: str, address: int):
    """
    将(symbol,address)配对加入符号表

    Args:
        symbol (str): 符号
        address (int): 十进制地址数字
    """
    symbolTable[symbol] = address

def contains (symbol: str):
    """
    符号表是否包含了指定的symbol

    Args:
        symbol (str): 符号
    """
    return symbol in symbolTable

def getAddress(symbol: str):
    """
    返回与symbol关联的地址

    Args:
        symbol (str): 符号
    """
    if contains(symbol):
        return symbolTable[symbol]
    else:
        raise Exception("字符表中没有该字符")