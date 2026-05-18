"""
Code模块
将Hack汇编语言助记符翻译成二进制码
"""

def dest(dest: str):
    """
    返回dest助记符的二进制码

    Args:
        dest (str): dest助记
    """
    if dest == 'null':
        return "000"
    elif dest == 'M':
        return "001"
    elif dest == 'D':
        return "010"
    elif dest == 'MD':
        return "011"
    elif dest == 'A':
        return "100"
    elif dest == 'AM':
        return "101"
    elif dest == 'AD':
        return "110"
    elif dest == 'AMD':
        return "111"

def comp(comp: str):
    """
    返回comp助记符的二进制码

    Args:
        comp (str): comp助记
    """
    comp_map = {
        # a=0 (无M)
        '0':   '0101010',
        '1':   '0111111',
        '-1':  '0111010',
        'D':   '0001100',
        'A':   '0110000',
        '!D':  '0001101',
        '!A':  '0110001',
        '-D':  '0001111',
        '-A':  '0110011',
        'D+1': '0011111',
        'A+1': '0110111',
        'D-1': '0001110',
        'A-1': '0110010',
        'D+A': '0000010',
        'D-A': '0010011',
        'A-D': '0000111',
        'D&A': '0000000',
        'D|A': '0010101',

        # a=1 (有M)
        'M':   '1110000',
        '!M':  '1110001',
        '-M':  '1110011',
        'M+1': '1110111',
        'M-1': '1110010',
        'D+M': '1000010',
        'D-M': '1010011',
        'M-D': '1000111',
        'D&M': '1000000',
        'D|M': '1010101',
    }

    if comp not in comp_map:
        raise ValueError(f"未知的 comp 助记符: {comp}")

    return comp_map[comp]

def jump(jump: str):
    """
    返回jump助记符的二进制码

    Args:
        jump (str): jump助记
    """
    if jump == 'null':
        return "000"
    elif jump == 'JGT':
        return "001"
    elif jump == 'JEQ':
        return "010"
    elif jump == 'JGE':
        return "011"
    elif jump == 'JLT':
        return "100"
    elif jump == 'JNE':
        return "101"
    elif jump == 'JLE':
        return "110"
    elif jump == 'JMP':
        return "111"
