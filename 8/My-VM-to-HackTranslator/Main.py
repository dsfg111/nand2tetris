# Main

from Parser import *
from CodeWriter import *
from pathlib import Path

def find_all_vm_files(root_dir):
    """
    递归查找 root_dir 下所有 .vm 文件（包括子目录）

    Args:
        root_dir (str or Path): 起始目录路径

    Returns:
        list[Path]: 所有 .vm 文件的 Path 对象列表
    """
    root = Path(root_dir)
    return list(root.rglob("*.vm"))  # rglob = recursive glob

directory = r"D:\Program Files\nand2tetris\nand2tetris\projects\8\FunctionCalls\FibonacciElement"
vm_files = find_all_vm_files(directory)

file_name = directory.split('\\')[-1]

setFileName(directory + "\\" + file_name + ".asm")
writeInit()

for filePath in vm_files:
  filePath = str(filePath)
  function_name = filePath.split('\\')[-1][:-3]
  commands = read(filePath)

  while hasMoreCommands(commands):
    command = advance(commands)
    type = commandType(command)
    if type == "C_ARITHMETIC":
      writeArithmetic(command)
    elif type == "C_PUSH" or type == "C_POP":
      writePushPop(command, arg1(command), arg2(command))
    elif type == "C_LABEL":
      writeLabel(f"{function_name}${arg1(command)}")
    elif type == "C_GOTO":
      writeGoto(f"{function_name}${arg1(command)}")
    elif type == "C_IF":
      writeIf(arg1(command))
    elif type == "C_FUNCTION":
      writeFunction(arg1(command), int(arg2(command)))
    elif type == "C_CALL":
      writeCall(arg1(command), int(arg2(command)))
    elif type == "C_RETURN":
      writeReturn()

close()
