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

directory = r"D:\Program Files\nand2tetris\nand2tetris\projects\7"
vm_files = find_all_vm_files(directory)

for filePath in vm_files:
  filePath = str(filePath)
  commands = read(filePath)
  setFileName(filePath[:-3] + ".asm")

  while hasMoreCommands(commands):
    command = advance(commands)
    if commandType(command) == "C_ARITHMETIC":
      writeArithmetic(command)
    else:
      writePushPop(command, arg1(command), arg2(command))

  close()
