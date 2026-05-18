import typing

KEYWORDS = {
  "class",
  "constructor",
  "function",
  "method",
  "field",
  "static",
  "var",
  "int",
  "char",
  "boolean",
  "void",
  "true",
  "false",
  "null",
  "this",
  "let",
  "do",
  "if",
  "else",
  "while",
  "return",
}

SYMBOLS = {
  '{',
  '}',
  '(',
  ')',
  '[',
  ']',
  '.',
  ',',
  ';',
  '+',
  '-',
  '*',
  '/',
  '&',
  '|',
  '<',
  '>',
  '=',
  '~',
}

class Tokenizer:
  """
  从输入流中删除所有的注释和空格,
  并根据Jack语法的规则将输入流分解成Jack语言的字元(终结符)
  """
  def __init__(self, input_file: typing.TextIO):
    self.input_file = input_file
    self.token: str = None
    self.cur_token_type: str = None
    self.has_more = True
    self.cur_char: str = ' '

  def has_more_tokens(self):
    """
    输入中是否还有字元
    """
    return self.has_more

  def advance(self):
    """
    从输入中读取下一个字元,使其成为当前字元,
    该函数仅当has_more_tokens()返回为真时才能调用,
    最初视状态是没有当前字元
    """
    finesh_token = False

    while not finesh_token:
      if self.cur_char == '':
        self.has_more = False
        finesh_token = True
      elif self.cur_char in [' ', '\t', '\n']:
        self.cur_char = self.input_file.read(1)
      elif self.cur_char == '/':
        next_char = self.input_file.read(1)
        if next_char == '*' or next_char == '/':
          self.read_command(next_char)
        else:
          self.read_symbol()
          finesh_token = True
      elif self.cur_char in SYMBOLS:
        self.read_symbol()
        finesh_token = True
      elif self.cur_char.isdigit():
        self.read_int_const()
        finesh_token = True
      elif self.cur_char == '\"':
        self.read_string_const()
        finesh_token = True
      elif self.cur_char == '_':
        self.read_identifier()
        finesh_token = True
      elif self.cur_char.isalpha():
        self.read_keyword_or_identifier()
        finesh_token = True
      else:
        raise ValueError(f"未知字符: {self.cur_char}")

  def read_command(self, next_char):
    if next_char == '*':
      c1, c2 = '', ''
      while not (c1 == '*' and c2 == '/'):
        c1 = c2
        c2 = self.input_file.read(1)

        if c2 == '':
          raise RuntimeError("未找到注释结束表识符")

      self.cur_char = self.input_file.read(1)
    elif next_char == '/':
      c = ''
      while c != '\n':
        c = self.input_file.read(1)

        if c == '':
          raise RuntimeError("未找到注释结束表识符")

      self.cur_char = self.input_file.read(1)
    else:
      raise ValueError(f"/{next_char} 不是注释表识")

  def read_symbol(self):
    self.token = self.cur_char
    self.cur_token_type = "SYMBOL"
    self.cur_char = self.input_file.read(1)

  def read_int_const(self):
    token_chars = []
    while self.cur_char.isdigit():
      token_chars.append(self.cur_char)
      self.cur_char = self.input_file.read(1)

    if self.cur_char.isalpha() or self.cur_char == '_':
      raise RuntimeError("识别到不正规以数字开头的标识符")

    token = ''.join(token_chars)
    if 0 <= int(token) <= 32767:
      self.token = token
      self.cur_token_type = "INT_CONST"
    else:
      raise ValueError(f"{token}数值超出范围0-32767")

  def read_string_const(self):
    token_chars = []
    self.cur_char = self.input_file.read(1)
    while self.cur_char != '\"':
      token_chars.append(self.cur_char)
      self.cur_char = self.input_file.read(1)

      if self.cur_char == '':
        raise RuntimeError("未找到字符串常量结尾符号(\")")

    self.cur_char = self.input_file.read(1)

    self.token = ''.join(token_chars)
    self.cur_token_type = "STRING_CONST"

  def read_identifier(self):
    token_chars = []
    while self.cur_char.isidentifier():
      token_chars.append(self.cur_char)
      self.cur_char = self.input_file.read(1)

    self.token = ''.join(token_chars)
    self.cur_token_type = "IDENTIFIER"

  def read_keyword_or_identifier(self):
    token_chars = []
    while self.cur_char.isidentifier():
      token_chars.append(self.cur_char)
      self.cur_char = self.input_file.read(1)

    self.token = ''.join(token_chars)
    if self.token in KEYWORDS:
      self.cur_token_type = "KEYWORD"
    else:
      self.cur_token_type = "IDENTIFIER"

  def token_type(self):
    """
    返回当前字元的类型
    """
    return self.cur_token_type

  def keyword(self):
    """
    返回当前字元的关键字,
    仅当token_type()返回值为KEYWORD时才调用
    """
    if self.cur_token_type != "KEYWORD":
      raise TypeError(f"当前类型{self.cur_token_type}不为KEYWORSD")

    return self.token.upper()

  def symbol(self):
    """
    返回当前字元的标识符,
    仅当token_type()返回值为 SYMBOL 时才调用
    """
    if self.cur_token_type != "SYMBOL":
      raise TypeError(f"当前类型{self.cur_token_type}不为 SYMBOL")

    return self.token

  def identifier(self):
    """
    返回当前字元的标识符,
    仅当token_type()返回值为 IDENTIFIER 时才调用
    """
    if self.cur_token_type != "IDENTIFIER":
      raise TypeError(f"当前类型{self.cur_token_type}不为 IDENTIFIER")

    return self.token

  def int_val(self):
    """
    返回当前字元的标识符,
    仅当token_type()返回值为 INT_CONST 时才调用
    """
    if self.cur_token_type != "INT_CONST":
      raise TypeError(f"当前类型{self.cur_token_type}不为 INT_CONST")

    return self.token

  def string_val(self):
    """
    返回当前字元的标识符,
    仅当token_type()返回值为 STRING_CONST 时才调用
    """
    if self.cur_token_type != "STRING_CONST":
      raise TypeError(f"当前类型{self.cur_token_type}不为 STRING_CONST")

    return self.token