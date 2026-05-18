from enum import Enum, auto

class SymbolKind(Enum):
  STATIC = "static"
  FIELD = "field"
  ARG = "arg"
  VAR = "var"


class SymbolTable:
  """
  符号表的抽象描述.
  符号表将程序中的标识符名称与其在编译过程中需
  属性(类型、分类、索引)关联起来.
  Jack程序的符号表有两种嵌套范围(类/子程序)
  """
  def __init__(self):
    self.table = {}      # 类的作用域符号表
    self.sub_table = {}  # 子程序作用域符号表

    self.static_idx = 0
    self.field_idx = 0
    self.argument_idx = 0
    self.var_idx = 0

  def start_subroutine(self):
    """
    开创新的子程序作用域
    (即将子程序的符号表重置)
    """
    self.sub_table.clear()
    self.argument_idx = 0
    self.var_idx = 0

  def define(self, name: str, type: str, kind: SymbolKind):
    """
    定义给定了名称、类型和分类的新标识符,并赋给它一个索引.
    STATIC 和 FIELD 标识符的作用域是整个类,
    ARG 和 VAR 的作用域是整个子程序.

    Args:
        name (str): 标识符名称
        type (str): 标识符类型
        kind (SymbolKind): 标识符分类
    """
    if kind == SymbolKind.STATIC:
      self.table[name] = [type, kind, self.static_idx]
      self.static_idx += 1
    elif kind == SymbolKind.FIELD:
      self.table[name] = [type, kind, self.field_idx]
      self.field_idx += 1
    elif kind == SymbolKind.ARG:
      self.sub_table[name] = [type, kind, self.argument_idx]
      self.argument_idx += 1
    elif kind == SymbolKind.VAR:
      self.sub_table[name] = [type, kind, self.var_idx]
      self.var_idx += 1

  def symbol_count(self, kind: SymbolKind) -> int:
    """
    返回已经定义在当前作用域内的标识符的数量

    Args:
        kind (SymbolKind): 标识符分类

    Returns:
        int: 标识符的数量
    """
    if kind == SymbolKind.STATIC:
      return self.static_idx
    elif kind == SymbolKind.FIELD:
      return self.field_idx
    elif kind == SymbolKind.ARG:
      return self.argument_idx
    elif kind == SymbolKind.VAR:
      return self.var_idx
    else:
      raise TypeError(f"{kind} 不符合SymbolKind")

  def kind_of(self, name: str) -> SymbolKind:
    """
    返回当前作用域内的标识符的种类.
    如果该标识符在当前作用域内是未知的,那么返回 NONE

    Args:
        name (str): 标识符名称

    Returns:
        SymbolKind: 标识符种类
    """
    if name in self.sub_table:
      return self.sub_table[name][1]
    elif name in self.table:
      return self.table[name][1]
    else:
      return None

  def type_of(self, name: str) -> str:
    """
    返回当前作用域内的标识符的类型

    Args:
        name (str): 标识符名称

    Returns:
        str: 标识符的类型
    """
    if name in self.sub_table:
      return self.sub_table[name][0]
    elif name in self.table:
      return self.table[name][0]
    else:
      raise ValueError(f"{name} 不在符号表中")

  def index_of(self, name: str) -> int:
    """
    返回当前作用域内的标识符的索引

    Args:
        name (str): 标识符名称

    Returns:
        int: 标识符的索引
    """
    if name in self.sub_table:
      return self.sub_table[name][2]
    elif name in self.table:
      return self.table[name][2]
    else:
      raise ValueError(f"{name} 不在符号表中")

