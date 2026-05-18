from collections import deque

def hasMoreCommands(lines: deque):
    """
    返回true,如果输入文件中还有更多命令

    Args:
        lines (deque<str>): 输入文件的行的队列
    """
    while lines:
        line = lines[0]
        if isCommand(line):
            return True
        else:
            lines.popleft()

    return False

def isCommand(line: str):
    """
    返回true,如果该行是否是指令或符号

    Args:
        line (str): 输入文件的一行
    """
    return isACommand(line) or isCCommand(line) or isLCommand(line)

def isACommand(line: str):
    """
    返回true，如果该行是A-指令
    A-指令：@value
    value是一个非负十进制数或表示该数值的符号

    Args:
        line (str): 输入文件的一行
    """
    if not line:
        return False
    return line[0] == "@"



def isCCommand(line: str):
    """
    返回true，如果该行是C-指令
    C-指令：dest=comp;jump
    dest或jump域都可以为空。
    如果dest为空，则“=”被省略;
    如果jump为空，则“;“被省略。

    Args:
        line (str): 输入文件的一行
    """
    if "//" in line:
        return False

    if isLCommand(line) or isACommand(line):
        return False

    keyWorlds = ['=', ';', 'A', 'D', 'M', '0', '1']
    for k in keyWorlds:
        if k in line:
            return True

    return False

def isLCommand(line: str):
    """
    返回true,如果该行是L-指令
    L-指令：(Xxx)
    实际上是伪命令，(Xxx)中的Xxx是符号

    Args:
        line (str): 输入文件的一行
    """
    if not line:
        return False

    return line[0] == '(' and line[-1] ==')'

def advance(lines: deque):
    """
    从输入读取下一条命令

    Args:
        lines (deque): 输入文件的各行队列
    """
    return lines.popleft()

def commandType(command: str):
    """
    返回当前命令的类型

    Args:
        command (str): 指令

    Raises:
        Exception: _description_

    Returns:
        str: 指令类型
    """
    if isACommand(command):
        return "A_COMMAND"
    elif isCCommand(command):
        return "C_COMMAND"
    elif isLCommand(command):
        return "L_COMMAND"
    else:
        raise Exception("输入不是命令")

def symbol(command: str):
    """
    返回形如@Xxx或(Xxx)的当前命令的符号或十进制值，
    仅当是A-指令或L-指令

    Args:
        command (str): A-指令或L-指令
    """
    if isACommand(command):
        return command[1:]
    elif isLCommand(command):
        return command[1:-1]
    else:
        raise Exception("输入不是A-指令或L-指令")

def dest(command: str):
    """
    返回当前C-指令的dest助记符

    Args:
        command (str): C-指令

    Raises:
        Exception: 不是C-指令

    Returns:
        str: 当前C-指令的dest助记符
    """
    if isCCommand(command):
        return splitCComand(command)[0]
    else:
        raise Exception("不是C-指令")

def comp(command: str):
    """
    返回当前C-指令的comp助记符

    Args:
        command (str): C-指令
    """
    if isCCommand(command):
        return splitCComand(command)[1]
    else:
        raise Exception("不是C-指令")

def jump(command: str):
    """
    返回当前C-指令的jump助记符

    Args:
        command (str): C-指令
    """
    if isCCommand(command):
        return splitCComand(command)[2]
    else:
        raise Exception("不是C-指令")

def splitCComand(command: str):
    """
    根据'=',';'将C-指令切分成[dest, comp, jump]三部分，
    如果dest或jump为空则为"null"

    Args:
        command (str): C-指令

    >>> splitCComand("A")
    ['null', 'A', 'null']
    >>> splitCComand("A=D+A")
    ['A', 'D+A', 'null']
    >>> splitCComand("0;JMP")
    ['null', '0', 'JMP']
    """
    result = []
    if isCCommand(command):
        rest = ""
        if '=' in command:
            dest, rest = command.split('=', 1)
            result.append(dest)
        else:
            rest = command
            result.append("null")

        if ';' in command:
            result.extend(rest.split(';', 1))
        else:
            result.append(rest)
            result.append("null")
    return result

if __name__ == "__main__":
    import doctest
    doctest.testmod()
