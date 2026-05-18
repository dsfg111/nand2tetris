import typing
from tokenizer import Tokenizer
from symbol_tabel import SymbolTable, SymbolKind
from VM_writer import VMWriter, Segment, Command

symbol_kind_to_segment = {
  "STATIC": Segment.STATIC,
  "FIELD": Segment.THIS,
  "ARG": Segment.ARG,
  "VAR": Segment.LOCAL,
}

class Compilation:
  """
  执行编译输出.
  从Tokenizer中得到输入,然后将分析后的结果放入输出文件或输出流.
  输出是通过一系列compolexxx()子程序生成的,
  每个子程序对应Jack语法中的一个语法要素xxx
  (可以是字元或构成语句的一般符号).
  这些程序之间约定如下:
  每个compolexxx()程序应该从Compoilation的输入中读取语法要素xxx,
  利用advance()函数取出当前要素xxx的下一个要素,
  并输出当前要素xxx的分析结果.
  因此,仅当下一个要素是xxx时,才会调用该要素对应的分析函数compilexxx()
  """
  def __init__(self, input_file: typing.TextIO, output_file: typing.TextIO):
    self.tokenizer = Tokenizer(input_file)
    self.symbol_tabel = SymbolTable()
    self.vm_writer = VMWriter(output_file)
    self.class_name: str = ""

    self.if_diff = 0      # if 语句的标签唯一id
    self.while_diff = 0   # while 语句的标签唯一id

    self.return_type: str = ""     # 当前函数的返回值类型
    self.subroutine_kind: str = "" # 当前子程序的类型
    self.subroutine_name: str = "" # 当前子程序的名字

    self.tokenizer.advance() # 文件开头必是class关键字
    if self.tokenizer.token != "class":
      raise ValueError(f"文件开头token: {self.tokenizer.token}, 不为class")
    self.compile_class()

  def advance(self):
    """
    tokenizer 向前进取下一个token, 并返回之前的token
    """
    token = self.tokenizer.token
    self.tokenizer.advance()

    return token

  def token(self):
    """
    返回当前token
    """
    return self.tokenizer.token

  def compile_class(self):
    """
    编译整个类
    """

    self.advance()                   # class
    self.class_name = self.advance()   # className
    self.advance()                   # {
    while self.token() != '}':
      if self.token() in ["static", "field"]:
        self.compile_class_var_dec()
      elif self.token() in ["constructor", "function", "method"]:
        self.compile_subroutine_dec()
      else:
        raise ValueError(f"token: {self.token()} 不符合规则")

    self.advance()                  # }


  def compile_class_var_dec(self):
    """
    编译静态声明或字段声明
    """
    kind = SymbolKind(self.advance())  # ('static'|'field')
    type = self.advance()              # type
    name = self.advance()              # varName
    self.symbol_tabel.define(name, type, kind)
    while self.token() != ';':
      self.advance()                 # ,
      name = self.advance()            # varName*
      self.symbol_tabel.define(name, type, kind)
    self.advance()    # ;


  def compile_subroutine_dec(self):
    """
    编译整个方法,函数或构造函数
    """
    self.symbol_tabel.start_subroutine()
    self.subroutine_kind = self.advance()  # ('constructor'|'function'|'method')
    self.return_type = self.advance()      # ('void'|type)
    self.subroutine_name = self.advance()  # subroutineName

    if self.subroutine_kind == "method":
      self.symbol_tabel.define("this", self.class_name, SymbolKind.ARG)

    self.advance()    # (
    self.compile_parameter_list()
    self.advance()    # )

    self.compile_subroutine_body()

  def compile_subroutine_body(self):
    """
    编译整个方法,函数或构造函数,主体部分
    """

    self.advance()    # {

    while self.tokenizer.token == "var":
      self.compile_var_dec()

    # function className.funcName n_args
    n_vars = self.symbol_tabel.symbol_count(SymbolKind.VAR)
    self.vm_writer.write_function(f"{self.class_name}.{self.subroutine_name}", n_vars)

    if self.subroutine_kind == "method":
      self.vm_writer.write_push(Segment.ARG, 0)
      self.vm_writer.write_pop(Segment.POINTER, 0)
    elif self.subroutine_kind == "constructor":
      # 分配对象内存: size = field count
      field_count = self.symbol_tabel.symbol_count(SymbolKind.FIELD)
      self.vm_writer.write_push(Segment.CONST, field_count)
      self.vm_writer.write_call("Memory.alloc", 1)
      self.vm_writer.write_pop(Segment.POINTER, 0)

    self.compile_statements()

    self.advance()    # }


  def compile_parameter_list(self):
    """
    编译参数列表(可能为空),不包含括号"( )",
    """
    if self.token() == ')':
      return
    else:
      type = self.advance()   # type
      name = self.advance()   # varName
      self.symbol_tabel.define(name, type, SymbolKind.ARG)
      while self.tokenizer.token != ')':
        self.advance()          # ,
        type = self.advance()   # type
        name = self.advance()   # varName
        self.symbol_tabel.define(name, type, SymbolKind.ARG)



  def compile_var_dec(self):
    """
    编译Var声明
    """
    self.advance()          # var
    type = self.advance()   # type
    name = self.advance()   # varName
    self.symbol_tabel.define(name, type, SymbolKind.VAR)

    while self.tokenizer.token != ';':
      self.advance()          # ,
      name = self.advance()   # varName
      self.symbol_tabel.define(name, type, SymbolKind.VAR)
    self.advance()            # ;


  def compile_statements(self):
    """
    编译一系列语句,不包含大括号"{ }"
    """
    while self.tokenizer.token != '}':
      if self.tokenizer.token == "let":
        self.compile_let_statement()
      elif self.tokenizer.token == "if":
        self.compile_if_statement()
      elif self.tokenizer.token == "while":
        self.compile_while_statement()
      elif self.tokenizer.token == "do":
        self.compile_do_statement()
      elif self.tokenizer.token == "return":
        self.compile_return_statement()
      else:
        raise ValueError(f"当前token: {self.tokenizer.token}, 不是语句关键词")


  def compile_let_statement(self):
    """
    编译 let 语句
    """
    self.advance()          # let
    name = self.advance()   # varName
    kind = self.symbol_tabel.kind_of(name)
    index = self.symbol_tabel.index_of(name)
    arr_flag = False
    if self.tokenizer.token == '[':
      # push varName
      self.vm_writer.write_push(symbol_kind_to_segment[kind.name], index)
      arr_flag = True
      self.advance() # [
      self.compile_expression()
      self.advance() # ]
      # add
      self.vm_writer.write_arithmetic(Command.ADD)
      # pop pointer 1
      self.vm_writer.write_pop(Segment.POINTER, 1)
    self.advance()   # =
    self.compile_expression()
    self.advance()   # ;
    if arr_flag:
      # pop that 0
      self.vm_writer.write_pop(Segment.THAT, 0)
    else:
      # pop varName
      self.vm_writer.write_pop(symbol_kind_to_segment[kind.name], index)

  def compile_if_statement(self):
    """
    编译 if 语句,包括可选的 else 从句
    """
    self.advance()   # if
    self.advance()   # (
    self.compile_expression()
    self.advance()   # )
    labele1 = f"{self.class_name}.IF{self.if_diff}"
    self.if_diff += 1
    labele2 = f"{self.class_name}.IF{self.if_diff}"
    self.if_diff += 1
    # if-goto L1
    self.vm_writer.write_if(labele1)
    # goto L2
    self.vm_writer.write_goto(labele2)
    self.advance()   # {
    # label L1
    self.vm_writer.write_label(labele1)
    self.compile_statements()
    self.advance()   # }
    if self.tokenizer.token == "else":
      self.advance() # else
      self.advance() # {
      # label L2
      self.vm_writer.write_label(labele2)
      self.compile_statements()
      self.advance() # }
    else:
      # label L2
      self.vm_writer.write_label(labele2)

  def compile_while_statement(self):
    """
    编译 while 语句
    """
    labele1 = f"{self.class_name}.WHILE{self.while_diff}"
    self.while_diff += 1
    labele2 = f"{self.class_name}.WHILE{self.while_diff}"
    self.while_diff += 1
    # label L1
    self.vm_writer.write_label(labele1)
    self.advance()    # while
    self.advance()    # (
    self.compile_expression()
    self.advance()    # )
    # not
    self.vm_writer.write_arithmetic(Command.NOT)
    # if-goto L2
    self.vm_writer.write_if(labele2)
    self.advance()    # {
    self.compile_statements()
    self.advance()    # }
    # goto L1
    self.vm_writer.write_goto(labele1)
    # label L2
    self.vm_writer.write_label(labele2)

  def compile_do_statement(self):
    """
    编译 do 语句
    """
    self.advance()   # do
    name = self.advance()   # varName
    self.compile_subroutine_call(name)
    self.advance()   # ;

  def compile_return_statement(self):
    """
    编译 return 语句
    """
    self.advance()   # return
    if self.tokenizer.token != ';':
      self.compile_expression()
    self.advance()   # ;
    if self.return_type == "void":
      # push 0
      self.vm_writer.write_push(Segment.CONST, 0)
    # return
    self.vm_writer.write_return()

  def compile_expression(self):
    """
    编译一个表达式
    """
    ops = ['+', '-', '*', '/', '&', '|', '<', '>', '=']
    op_map = {
      '+': Command.ADD,
      '-': Command.SUB,
      '&': Command.AND,
      '|': Command.OR,
      '<': Command.LT,
      '>': Command.GT,
      '=': Command.EQ,
    }

    self.compile_term()
    while self.tokenizer.token in ops:
      op = self.advance()    # op
      self.compile_term()
      if op in op_map:
        self.vm_writer.write_arithmetic(op_map[op])
      elif op == '*':
        self.vm_writer.write_call("Math.multiply", 2)
      elif op == '/':
        self.vm_writer.write_call("Math.divide", 2)
      else:
        raise ValueError(f"Unsupported operator: {op}")

  def compile_term(self):
    """
    编译一个"term".本程序在从“多种可能的分析规则中做出决策”
    的时候会遇到一点难度.
    特别是当前字元为标识符,
    那么本程序就须区分变量、数组、子程序调用这三种情况.
    通过提前查看小一个字元(可以为“[”,“(”或“.”),
    就可以区分这三种可能性了.
    后续任何其他字元都不属于这个term,故不需要取用
    """
    unaryOp = ['-', '~']
    keywordConstant = ["true", "false", "null", "this"]

    if self.tokenizer.token_type() == "INT_CONST":
      const = self.advance()   # integerConstant
      # push integerConstant
      self.vm_writer.write_push(Segment.CONST, int(const))
    elif self.tokenizer.token_type() == "STRING_CONST":
      str_const = self.advance()  # stringConatant
      # push length
      self.vm_writer.write_push(Segment.CONST, len(str_const))
      # call String.new
      self.vm_writer.write_call("String.new", 1)
      for c in str_const:
        # push c
        self.vm_writer.write_push(Segment.CONST, ord(c))
        # call String.appendChar 2
        self.vm_writer.write_call("String.appendChar", 2)
    elif self.token() in keywordConstant:
      keyword = self.advance()  # keywordConstant
      if keyword in ["false", "null"]:
        # push 0
        self.vm_writer.write_push(Segment.CONST, 0)
      elif keyword == "true":
        # push -1
        # push 1
        self.vm_writer.write_push(Segment.CONST, 1)
        # neg
        self.vm_writer.write_arithmetic(Command.NEG)
      elif keyword == "this":
        # push pointer 0
        self.vm_writer.write_push(Segment.POINTER, 0)
      else:
        raise ValueError(f"keyword: {keyword}, 不符合规定")
    elif self.tokenizer.token_type() == "IDENTIFIER":
      name = self.advance()      # varName
      if self.tokenizer.token == '[':
        kind = self.symbol_tabel.kind_of(name)
        index = self.symbol_tabel.index_of(name)
        # push varName
        self.vm_writer.write_push(symbol_kind_to_segment[kind.name], index)
        self.advance()    # [
        self.compile_expression()
        self.advance()    # ]
        # add
        self.vm_writer.write_arithmetic(Command.ADD)
        # pop pointer 1
        self.vm_writer.write_pop(Segment.POINTER, 1)
        # push that 0
        self.vm_writer.write_push(Segment.THAT, 0)
      elif self.tokenizer.token in ['(', '.']:
        self.compile_subroutine_call(name)
    elif self.tokenizer.token == '(':
      self.advance()      # (
      self.compile_expression()
      self.advance()      # )
    elif self.tokenizer.token in unaryOp:
      unary_op = self.advance()      # unaryOP
      self.compile_term()
      if unary_op == '-':
        # neg
        self.vm_writer.write_arithmetic(Command.NEG)
      elif unary_op == '~':
        # not
        self.vm_writer.write_arithmetic(Command.NOT)
    else:
      raise ValueError(f"token: {self.tokenizer.token} 不符合term规则")

  def compile_subroutine_call(self, name):
    """
    编译一个子程序调用

    Args:
        name (str): subroutineName | (className | varName)
    """
    if self.tokenizer.token == '(':
      # method call: this.method()
      # push this
      self.vm_writer.write_push(Segment.POINTER, 0)
      self.advance()       # (
      n_args = self.compile_expression_list()
      self.advance()       # )
      # call subroutineName
      self.vm_writer.write_call(f"{self.class_name}.{name}", n_args+1)
    elif self.tokenizer.token == '.':
      self.advance()       # .
      sub_name = self.advance()       # subroutineName
      self.advance()       # (
      n_args = self.compile_expression_list()
      self.advance()       # )

      # 检查 "name" 是否是变量
      if self.symbol_tabel.kind_of(name) is not None:
        kind = self.symbol_tabel.kind_of(name)
        index = self.symbol_tabel.index_of(name)
        typ = self.symbol_tabel.type_of(name)
        # push obj
        self.vm_writer.write_push(symbol_kind_to_segment[kind.name], index)
        # call obj.sub_name
        self.vm_writer.write_call(f"{typ}.{sub_name}", n_args+1)
      else:
        # static call
        self.vm_writer.write_call(f"{name}.{sub_name}", n_args)
    else:
      raise ValueError(f"token: {self.tokenizer.token} 不符合subroutineCall规则")

  def compile_expression_list(self):
    """
    编译由逗号分隔的表达式列表(可能为空), 返回表达式的数量
    """
    if self.tokenizer.token == ')':
      return 0
    else:
      self.compile_expression()
      cnt = 1
      while self.tokenizer.token == ',':
        self.advance()     # ,
        self.compile_expression()
        cnt += 1
      return cnt
