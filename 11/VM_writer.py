import typing
from enum import Enum, auto

class Segment(Enum):
  """
  虚拟内存段
  """
  CONST = "constant"
  ARG = "argument"
  LOCAL = "local"
  STATIC = "static"
  THIS = "this"
  THAT = "that"
  POINTER = "pointer"
  TEMP = "temp"

class Command(Enum):
  """
  VM 算数命令
  """
  ADD = "add"
  SUB = "sub"
  NEG = "neg"
  EQ = "eq"
  GT = "gt"
  LT = "lt"
  AND = "and"
  OR = "or"
  NOT = "not"

class VMWriter:
  """
  使用VM命令语法,将VM命令写入文件
  """
  def __init__(self, output_file: typing.TextIO):
    self.output_file = output_file

  def file_write(self, content: str):
    """
    将给定内容写入输出文件

    Args:
        content (str): 写入内容
    """
    self.output_file.write(content)

  def write_push(self, segment: Segment, index: int):
    """
    写入 VM push 命令

    Args:
        segment (Segment): 写入的虚拟内存段
        index (int): 索引
    """
    self.file_write(f"push {segment.value} {index}\n")

  def write_pop(self, segment: Segment, index: int):
    """
    写入 VM pop 命令

    Args:
        segment (Segment): 写入的虚拟内存段
        index (int): 索引
    """
    self.file_write(f"pop {segment.value} {index}\n")

  def write_arithmetic(self, command: Command):
    """
    写入VM算数命令

    Args:
        command (Command): VM算数命令
    """
    self.file_write(f"{command.value}\n")

  def write_label(self, label: str):
    """
    写入 VM label 命令

    Args:
        label (str): VM label
    """
    self.file_write(f"label {label}\n")

  def write_goto(self, label: str):
    """
    写入 VM goto 命令

    Args:
        label (str): VM label
    """
    self.file_write(f"goto {label}\n")

  def write_if(self, label: str):
    """
    写入 VM if-goto 命令

    Args:
        label (str): VM label
    """
    self.file_write(f"if-goto {label}\n")

  def write_call(self, name: str, n_args: int):
    """
    写入 VM call 命令

    Args:
        name (str): 函数名
        n_args (int): 函数参数数量
    """
    self.file_write(f"call {name} {n_args}\n")

  def write_function(self, name: str, n_args: int):
    """
    写入 VM function 命令

    Args:
        name (str): 函数名
        n_args (int): 函数参数数量
    """
    self.file_write(f"function {name} {n_args}\n")

  def write_return(self):
    """
    写入 VM return 命令
    """
    self.file_write("return\n")

  def close(self):
    """
    关闭输出文件
    """
    self.output_file.close()
