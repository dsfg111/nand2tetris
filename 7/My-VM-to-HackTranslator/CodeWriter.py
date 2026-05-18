
# 输出文件
outfile = None

# 算数比较命令标签符号唯一id
eq_cmd_id = 0
gt_cmd_id = 0
lt_cmd_id = 0

def setFileName(filename: str):
  """
  通知代码写入程序,新的VM文件翻译过程已经开始

  Args:
      filename (str): 文件名或路径
  """
  global outfile
  outfile = open(filename, 'w', encoding='utf-8')

def writeArithmetic(command: str):
  """
  将给定的算术操作所对应的汇编代码写至输出

  Args:
      command (str): 指令字符串
  """
  outfile.write(transArithmetic(command))

def transArithmetic(command: str):
  """
  将算术操作翻译为汇编命令字符串

  Args:
      command (str): _description_

  >>> transArithmetic("add")
  '@SP\\nAM=M-1\\nD=M\\nA=A-1\\nA=M\\nD=D+A\\n@SP\\nA=M-1\\nM=D\\n'
  """
  # 翻译比较运算
  global eq_cmd_id, gt_cmd_id, lt_cmd_id

  x_y_comp = "@SP\nAM=M-1\nD=M\nA=A-1\nA=M\nD=A-D\n"

  if command == "eq":
    symbol_true = f"EQ_TRUE_{eq_cmd_id}"
    symbol_end = f"END_EQ_{eq_cmd_id}"
    eq_cmd_id += 1
    return (x_y_comp +
            f"@{symbol_true}\n" +
            "D;JEQ\n@SP\nA=M-1\nM=0\n" +
            f"@{symbol_end}\n0;JMP\n" +
            f"({symbol_true})\n" +
            "@SP\nA=M-1\nM=-1\n" +
            f"({symbol_end})\n")
  elif command == "gt":
    symbol_true = f"GT_TRUE_{gt_cmd_id}"
    symbol_end = f"END_GT_{gt_cmd_id}"
    gt_cmd_id += 1
    return (x_y_comp +
            f"@{symbol_true}\n" +
            "D;JGT\n@SP\nA=M-1\nM=0\n" +
            f"@{symbol_end}\n0;JMP\n" +
            f"({symbol_true})\n" +
            "@SP\nA=M-1\nM=-1\n" +
            f"({symbol_end})\n")
  elif command == "lt":
    symbol_true = f"LT_TRUE_{lt_cmd_id}"
    symbol_end = f"END_LT_{lt_cmd_id}"
    lt_cmd_id += 1
    return (x_y_comp +
            f"@{symbol_true}\n" +
            "D;JLT\n@SP\nA=M-1\nM=0\n" +
            f"@{symbol_end}\n0;JMP\n" +
            f"({symbol_true})\n" +
            "@SP\nA=M-1\nM=-1\n" +
            f"({symbol_end})\n")

  x_y_op_head = "@SP\nAM=M-1\nD=M\nA=A-1\nA=M\n"
  x_y_op_tail = "@SP\nA=M-1\nM=D\n"

  y_op = "@SP\nA=M-1\n"


  dir = {
    # x,y两位操作运算
    "add": x_y_op_head + "D=D+A\n" + x_y_op_tail,
    "sub": x_y_op_head + "D=A-D\n" + x_y_op_tail,
    "and": x_y_op_head + "D=D&A\n" + x_y_op_tail,
    "or": x_y_op_head + "D=D|A\n" + x_y_op_tail,

    # y一位操作运算
    "neg": y_op + "M=-M\n",
    "not": y_op + "M=!M\n",
  }

  return dir[command]

def writePushPop(command: str, segment: str, index: int):
  """
  将给定的command(命令类型为C_PUSH或C_POP)所对应的汇编代码写至输出

  Args:
      command (str): C_PUSH或C_POP
      segment (str): 指定的虚拟内存段
      index (int): 内存段对应的第index个内存
  """
  outfile.write(transPushPop(command, segment, index))

def transPushPop(command: str, segment: str, index: int):
  """
  将给定的command(命令类型为C_PUSH或C_POP)翻译为所对应的汇编代码

  Args:
      command (str): C_PUSH或C_POP
      segment (str): 指定的虚拟内存段
      index (int): 内存段对应的第index个内存
  """
  if command[:4] == "push":
    return transPush(segment, index)
  elif command[:3] == "pop":
    return transPop(segment, index)

def transPush(segment: str, index: int):
  if segment == "constant":
    return f"@{index}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "argument":
    return f"@{index}\nD=A\n@ARG\nA=D+M\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "local":
    return f"@{index}\nD=A\n@LCL\nA=D+M\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "static":
    return f"@{index}\nD=A\n@16\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "this":
    return f"@{index}\nD=A\n@THIS\nA=D+M\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "that":
    return f"@{index}\nD=A\n@THAT\nA=D+M\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "pointer":
    return f"@{index}\nD=A\n@3\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"
  elif segment == "temp":
    return f"@{index}\nD=A\n@5\nA=D+A\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n"

def transPop(segment: str, index: int):
  if segment == "argument":
    return f"@{index}\nD=A\n@ARG\nD=D+M\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "local":
    return f"@{index}\nD=A\n@LCL\nD=D+M\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "this":
    return f"@{index}\nD=A\n@THIS\nD=D+M\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "that":
    return f"@{index}\nD=A\n@THAT\nD=D+M\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "pointer":
    return f"@{index}\nD=A\n@3\nD=D+A\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "temp":
    return f"@{index}\nD=A\n@5\nD=D+A\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"
  elif segment == "static":
    return f"@{index}\nD=A\n@16\nD=D+A\n@13\nM=D\n@SP\nAM=M-1\nD=M\n@13\nA=M\nM=D\n"

def close():
  """
  关闭输出文件
  """
  outfile.close()

if __name__ == "__main__":
  import doctest
  doctest.testmod()