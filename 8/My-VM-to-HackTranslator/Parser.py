# Parser

from collections import deque

from collections import deque

def read(filePath: str):
  """
  读取给定路径文件，去除空行和注释（包括行尾注释），
  处理后存储到命令队列中，返回命令队列

  Args:
      filePath (str): 文件路径

  >>> read("StackArithmetic/SimpleAdd/SimpleAdd.vm")
  deque(['push constant 7', 'push constant 8', 'add'])
  """
  commands = deque()

  with open(filePath, 'r', encoding='utf-8') as f:
      for line in f:
          # 移除行尾注释：找到 // 并截断（注意 // 可能出现在字符串中，但 VM 语言无字符串，安全）
          if '//' in line:
              line = line.split('//', 1)[0]  # 只分割一次，取注释前部分
          line = line.strip()
          if line:  # 非空行
              commands.append(line)

  return commands

def hasMoreCommands(commands: deque):
  """
  返回true,如果还有更多命令

  Args:
      commands (deque): 命令队列

  >>> hasMoreCommands(deque([]))
  False
  >>> hasMoreCommands(deque([1, 2]))
  True
  """
  return len(commands) != 0

def advance(commands: deque):
  """
  读取下一条指令,仅当hasMoreComamnds()返回true时,才可调用

  Args:
      commands (deque): 命令队列

  >>> advance(deque([1, 2, 3]))
  1
  """
  return commands.popleft()

def commandType(command: str):
  """
  返回当前VM命令的类型

  Args:
      command (str): 命令字符串

  >>> commandType("add")
  'C_ARITHMETIC'
  >>> commandType("lt")
  'C_ARITHMETIC'
  >>> commandType("push segment index")
  'C_PUSH'
  >>> commandType("pop segment index")
  'C_POP'
  """
  cmd = command.split()[0]

  dir = {
      # 算数命令
      "add": "C_ARITHMETIC",
      "sub": "C_ARITHMETIC",
      "neg": "C_ARITHMETIC",
      "eq": "C_ARITHMETIC",
      "gt": "C_ARITHMETIC",
      "lt": "C_ARITHMETIC",
      "and": "C_ARITHMETIC",
      "or": "C_ARITHMETIC",
      "not": "C_ARITHMETIC",

      # 内存访问命令
      "push": "C_PUSH",
      "pop": "C_POP",

      # 程序流程控制命令
      "label": "C_LABEL",
      "goto": "C_GOTO",
      "if-goto": "C_IF",

      # 函数调用命令
      "function": "C_FUNCTION",
      "call": "C_CALL",
      "return": "C_RETURN"
  }

  return dir[cmd]

def arg1(command: str):
  """
  返回当前命令的第一个参数.
  如果当前命令类型为C_ARITHMETIC,则返回命令本身.
  如果命令类型为C_RETURN,不该调用本程序

  Args:
      command (str): 命令字符串

  >>> arg1("add")
  'add'
  >>> arg1("push segment index")
  'segment'
  >>> arg1("pop segment index")
  'segment'
  """
  if commandType(command) == "C_ARITHMETIC":
    return command
  else:
    arg1 = command.split()[1]
    return arg1

def arg2(command: str):
  """
  返回当前命令的第二个参数.
  仅当命令类型为C_PUSH,C_POP,C_FUNCTION,C_CALL时,才可调用

  Args:
      command (str): 命令字符串

  >>> arg2("push segment index")
  'index'
  >>> arg2("pop segment index")
  'index'
  """
  return command.split()[2]


if __name__ == "__main__":
  import doctest
  doctest.testmod()