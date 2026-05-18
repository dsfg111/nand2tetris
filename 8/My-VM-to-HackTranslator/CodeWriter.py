# CodeWriter

# 输出文件
outfile = None

# 算数比较命令标签符号唯一id
eq_cmd_id = 0
gt_cmd_id = 0
lt_cmd_id = 0

# 返回地址标签唯一id
return_address_id = 0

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

def writeInit():
  """
  编写执行VM初始化的汇编代码,也称为引导程序代码.
  该代码必须被置于输出文件的开头
  """
  outfile.write("@256\nD=A\n@SP\nM=D\n")
  # Manually write call Sys.init 0 with a unique return label
  outfile.write("@BOOTSTRAP_HALT\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  outfile.write("@LCL\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  outfile.write("@ARG\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  outfile.write("@THIS\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  outfile.write("@THAT\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  outfile.write("@0\nD=A\n@5\nD=D+A\n@SP\nD=M-D\n@ARG\nM=D\n")
  outfile.write("@SP\nD=M\n@LCL\nM=D\n")
  outfile.write("@Sys.init\n0;JMP\n")
  outfile.write("(BOOTSTRAP_HALT)\n@BOOTSTRAP_HALT\n0;JMP\n")

def writeLabel(label: str):
  """
  编写label命令的汇编代码

  Args:
      label (str): 标签
  """
  outfile.write(f"({label})\n")

def writeGoto(label: str):
  """
  编写执行goto命令的汇编代码

  Args:
      label (str): 标签
  """
  outfile.write(f"@{label}\n0;JMP\n")

def writeIf(label: str):
  """
  编写执行if-goto命令的汇编代码

  Args:
      label (str): 标签
  """
  outfile.write(f"@SP\nAM=M-1\nD=M\n@{label}\nD;JNE\n")

def writeCall(functionName: str, numArgs: int):
  """
  编写执行call命令的汇编代码

  Args:
      functionName (str): 函数名
      numArgs (int): 函数参数个数
  """
  global return_address_id
  return_address_label = f"RETURN_ADDRESS_{return_address_id}"
  return_address_id += 1

  # push return-adress
  outfile.write(f"@{return_address_label}\nD=A\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  # push LCL
  outfile.write("@LCL\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  # push ARG
  outfile.write("@ARG\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  # push THIS
  outfile.write("@THIS\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  # push THAT
  outfile.write("@THAT\nD=M\n@SP\nA=M\nM=D\n@SP\nM=M+1\n")
  # ARG = SP-n-5
  outfile.write(f"@{numArgs}\nD=A\n@5\nD=D+A\n@SP\nD=M-D\n@ARG\nM=D\n")
  # LCL = SP
  outfile.write("@SP\nD=M\n@LCL\nM=D\n")
  # goto f
  writeGoto(functionName)
  # 为返回地址声明一个标签
  writeLabel(return_address_label)

def writeReturn():
  """
  编写执行return命令的汇编代码
  """
  # FRAME = LCL, FRAME是临时变量
  outfile.write("@LCL\nD=M\n@R13\nM=D\n")
  # RET = * (FRAME-5), 将返回地址放入临时变量中
  outfile.write("@R13\nD=M\n@5\nA=D-A\nD=M\n@R14\nM=D\n")
  # * ARG = pop(), 重置调用者的值
  outfile.write("@SP\nA=M-1\nD=M\n@ARG\nA=M\nM=D\n")
  # SP = ARG + 1
  outfile.write("@ARG\nD=M+1\n@SP\nM=D\n")
  # THAT = * (FRAME-1)
  outfile.write("@R13\nA=M-1\nD=M\n@THAT\nM=D\n")
  # THIS = * (FRAME-2)
  outfile.write("@R13\nD=M\n@2\nA=D-A\nD=M\n@THIS\nM=D\n")
  # ARG = * (FRAME-3)
  outfile.write("@R13\nD=M\n@3\nA=D-A\nD=M\n@ARG\nM=D\n")
  # LCL = * (FRAME-4)
  outfile.write("@R13\nD=M\n@4\nA=D-A\nD=M\n@LCL\nM=D\n")
  # goto RET
  outfile.write("@R14\nA=M\n0;JMP\n")

def writeFunction(functionName: str, numLocals: int):
  """
  编写执行function命令的汇编代码

  Args:
      functionName (str): 函数名
      numLocals (int): 函数局部变量的个数
  """
  # 为函数入口声明一个标签
  writeLabel(functionName)
  # 重复k(局部变量的个数)次 PUSH 0
  for _ in range(numLocals):
    outfile.write("@SP\nA=M\nM=0\n@SP\nM=M+1\n")



if __name__ == "__main__":
  import doctest
  doctest.testmod()