import typing
from tokenizer import Tokenizer

type_to_label = {
  "KEYWORD": "keyword",
  "SYMBOL": "symbol",
  "INT_CONST": "integerConstant",
  "STRING_CONST": "stringConstant",
  "IDENTIFIER": "identifier",
}

def is_non_terminal(token: str) -> bool:
  """
  判断token是否是非终结符:
  * class, classVarDec, subroutineDec, parameterList, subroutineBode, varDec;
  * statements, whileStatement, ifStatement, returnStatement, letStatement, doStatement;
  * expression, term, expressionList.

  Args:
      token (str): 字元

  Returns:
      bool: true(是非终结符)
  """
  return token in ['{', '(',
                   "class",
                   "static", "field",
                   "constructor", "function", "method",
                   'var',
                   'let', 'if', 'while', 'do', 'return',]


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
    self.output_file = output_file

    self.tokenizer.advance() # 文件开头必是class关键字
    if self.tokenizer.token != "class":
      raise ValueError(f"文件开头token: {self.tokenizer.token}, 不为class")
    self.compile_class()

  def write_terminal(self):
    label = type_to_label[self.tokenizer.token_type()]
    if self.tokenizer.token == '<':
      self.output_file.write(f"<{label}> &lt; </{label}>\n")
    elif self.tokenizer.token == '>':
      self.output_file.write(f"<{label}> &gt; </{label}>\n")
    elif self.tokenizer.token == '&':
      self.output_file.write(f"<{label}> &amp </{label}>\n")
    else:
      self.output_file.write(f"<{label}> {self.tokenizer.token} </{label}>\n")

    self.tokenizer.advance()


  def compile_class(self):
    """
    编译整个类
    """
    self.output_file.write("<class>\n")

    self.write_terminal()    # class
    self.write_terminal()    # className
    self.write_terminal()    # {
    while self.tokenizer.token != '}':
      if self.tokenizer.token in ["static", "field"]:
        self.compile_class_var_dec()
      elif self.tokenizer.token in ["constructor", "function", "method"]:
        self.compile_subroutine_dec()
      else:
        raise ValueError(f"token: {self.tokenizer.token} 不符合规则")

    self.write_terminal()    # }

    self.output_file.write("</class>\n")

  def compile_class_var_dec(self):
    """
    编译静态声明或字段声明
    """
    self.output_file.write("<classVarDec>\n")

    while self.tokenizer.token != ';':
      self.write_terminal()
    self.write_terminal()    # ;

    self.output_file.write("</classVarDec>\n")

  def compile_subroutine_dec(self):
    """
    编译整个方法,函数或构造函数
    """
    self.output_file.write("<subroutineDec>\n")

    self.write_terminal()    # ('constructor'|'function'|'method')
    self.write_terminal()    # ('void'|type)
    self.write_terminal()    # subroutineName

    self.write_terminal()    # (
    self.compile_parameter_list()
    self.write_terminal()    # )

    self.compile_subroutine_body()

    self.output_file.write("</subroutineDec>\n")

  def compile_subroutine_body(self):
    """
    编译整个方法,函数或构造函数,主体部分
    """
    self.output_file.write("<subroutineBody>\n")

    self.write_terminal()    # {

    while self.tokenizer.token == "var":
      self.compile_var_dec()

    self.compile_statements()

    self.write_terminal()    # }

    self.output_file.write("</subroutineBody>\n")

  def compile_parameter_list(self):
    """
    编译参数列表(可能为空),不包含括号"( )"
    """
    if self.tokenizer.token == ')':
      self.output_file.write("<parameterList> </parameterList>\n")
    else:
      self.output_file.write("<parameterList>\n")

      while self.tokenizer.token != ')':
        self.write_terminal()

      self.output_file.write("</parameterList>\n")

  def compile_var_dec(self):
    """
    编译Var声明
    """
    self.output_file.write("<varDec>\n")

    while self.tokenizer.token != ';':
      self.write_terminal()
    self.write_terminal()     # ;

    self.output_file.write("</varDec>\n")

  def compile_statements(self):
    """
    编译一系列语句,不包含大括号"{ }"
    """
    self.output_file.write("<statements>\n")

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

    self.output_file.write("</statements>\n")

  def compile_let_statement(self):
    """
    编译 let 语句
    """
    self.output_file.write("<letStatement>\n")

    self.write_terminal()   # let
    self.write_terminal()   # varName
    if self.tokenizer.token == '[':
      self.write_terminal() # [
      self.compile_expression()
      self.write_terminal() # ]
    self.write_terminal()   # =
    self.compile_expression()
    self.write_terminal()   # ;

    self.output_file.write("</letStatement>\n")

  def compile_if_statement(self):
    """
    编译 if 语句,包括可选的 else 从句
    """
    self.output_file.write("<ifStatement>\n")

    self.write_terminal()   # if
    self.write_terminal()   # (
    self.compile_expression()
    self.write_terminal()   # )
    self.write_terminal()   # {
    self.compile_statements()
    self.write_terminal()   # }
    if self.tokenizer.token == "else":
      self.write_terminal() # else
      self.write_terminal() # {
      self.compile_statements()
      self.write_terminal() # }

    self.output_file.write("</ifStatement>\n")

  def compile_while_statement(self):
    """
    编译 while 语句
    """
    self.output_file.write("<whileStatement>\n")

    self.write_terminal()    # while
    self.write_terminal()    # (
    self.compile_expression()
    self.write_terminal()    # )
    self.write_terminal()    # {
    self.compile_statements()
    self.write_terminal()    # }

    self.output_file.write("</whileStatement>\n")

  def compile_do_statement(self):
    """
    编译 do 语句
    """
    self.output_file.write("<doStatement>\n")

    self.write_terminal()   # do
    self.write_terminal()   # varName
    self.compile_subroutine_call()
    self.write_terminal()   # ;

    self.output_file.write("</doStatement>\n")

  def compile_return_statement(self):
    """
    编译 return 语句
    """
    self.output_file.write("<returnStatement>\n")

    self.write_terminal()   # return
    if self.tokenizer.token != ';':
      self.compile_expression()
    self.write_terminal()   # ;

    self.output_file.write("</returnStatement>\n")

  def compile_expression(self):
    """
    编译一个表达式
    """
    op = ['+', '-', '*', '/', '&', '|', '<', '>', '=']

    self.output_file.write("<expression>\n")

    self.compile_term()
    while self.tokenizer.token in op:
      self.write_terminal()    # op
      self.compile_term()

    self.output_file.write("</expression>\n")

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

    self.output_file.write("<term>\n")

    if (self.tokenizer.token_type() in ["INT_CONST", "STRING_CONST"] or
       self.tokenizer.token in keywordConstant):
      self.write_terminal()
    elif self.tokenizer.token_type() == "IDENTIFIER":
      self.write_terminal()      # varName
      if self.tokenizer.token == '[':
        self.write_terminal()    # [
        self.compile_expression()
        self.write_terminal()    # ]
      elif self.tokenizer.token in ['(', '.']:
        self.compile_subroutine_call()
    elif self.tokenizer.token == '(':
      self.write_terminal()      # (
      self.compile_expression()
      self.write_terminal()      # )
    elif self.tokenizer.token in unaryOp:
      self.write_terminal()      # unaryOP
      self.compile_term()
    else:
      raise ValueError(f"token: {self.tokenizer.token} 不符合term规则")

    self.output_file.write("</term>\n")

  def compile_subroutine_call(self):
    """
    编译一个子程序调用,
    调用前要先使用self.write_terminal()写入varName
    """
    # subroutineName |
    # (className | varName)
    if self.tokenizer.token == '(':
      self.write_terminal()       # (
      self.compile_expression_list()
      self.write_terminal()       # )
    elif self.tokenizer.token == '.':
      self.write_terminal()       # .
      self.write_terminal()       # subroutineName
      self.write_terminal()       # (
      self.compile_expression_list()
      self.write_terminal()       # )
    else:
      raise ValueError(f"token: {self.tokenizer.token} 不符合subroutineCall规则")

  def compile_expression_list(self):
    """
    编译由逗号分隔的表达式列表(可能为空)
    """
    if self.tokenizer.token == ')':
      self.output_file.write("<expressionList> </expressionList>\n")
    else:
      self.output_file.write("<expressionList>\n")

      self.compile_expression()
      while self.tokenizer.token == ',':
        self.write_terminal()     # ,
        self.compile_expression()

      self.output_file.write("</expressionList>\n")
