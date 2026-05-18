import os
import sys
import typing
from parser import Parser
from code_writer import CodeWriter

def init_bootstrap(code_writer: CodeWriter, output_file: typing.TextIO):
  output_file.write(
"""
@256
D=A
@SP
M=D
"""
  )
  code_writer.write_call("Sys.init", 0)

def translate_file(
  input_file: typing.TextIO, output_file: typing.TextIO,
  bootstrap: bool) -> None:
  parser = Parser(input_file)
  code_writer = CodeWriter(output_file)
  if bootstrap:
    init_bootstrap(code_writer, output_file)
    code_writer.write_return()
  parser.advance()
  while parser.has_more_commands():
    if parser.command.type == "C_PUSH":
      code_writer.write_push(parser.command.arg1, parser.command.arg2)
    elif parser.command.type == "C_POP":
      code_writer.write_pop(parser.command.arg1, parser.command.arg2)
    elif parser.command.type == "C_ARITHMETIC":
      code_writer.write_arithmetic(parser.command.short)
    elif parser.command.type == "C_IF":
      code_writer.write_if(parser.command.arg1)
    elif parser.command.type == "C_GOTO":
      code_writer.write_goto(parser.command.arg1)
    elif parser.command.type == "C_CALL":
      code_writer.write_call(parser.command.arg1, parser.command.arg2)
    elif parser.command.type == "C_RETURN":
      code_writer.write_return()
    elif parser.command.type == "C_LABEL":
      code_writer.write_label(parser.command.arg1)
    elif parser.command.type == "C_FUNCTION":
      code_writer.write_function(parser.command.arg1, parser.command.arg2)
    parser.advance()

if "__main__" == __name__:
  if not len(sys.argv) == 2:
    sys.exit("Invalid usage, please use: VMtranslator <input path>")
  argument_path = os.path.abspath(sys.argv[1])
  if os.path.isdir(argument_path):
    files_totranslate = [
      os.path.join(argument_path, filename)
      for filename in os.listdir(argument_path)
    ]
    output_path = os.path.join(argument_path, os.path.basename(argument_path))
  else:
    files_totranslate = [argument_path]
    output_path, extension = os.path.splitext(argument_path)

  output_path += ".asm"
  bootstrap = True
  with open(output_path, 'w') as output_file:
    for input_path in files_totranslate:
      filename, extension = os.path.splitext(input_path)
      if extension.lower() != ".vm":
        continue
      with open(input_path, 'r') as input_file:
        translate_file(input_file, output_file, bootstrap)
      bootstrap = False
