import typing
import os
from consts import *


class CodeWriter:
  def __init__(self, output_stream: typing.TextIO) -> None:
    self.file = output_stream
    self.set_file_name(self.file.name)
    self.diff = 0
    self.curr_func = "Sys.init"
    self.call_stack = []
    self.func_diff = func_diff

  def set_file_name(self, filename: str) -> None:
    self.input_filename, self.input_extension = os.path.splitext(os.path.basename(filename))

  def write_add(self):
    self.file.write(
"""
@SP
AM=M-1
D=M
@SP
A=M-1
M=D+M
"""
    )

  def write_sub(self):
    self.file.write(
"""
@SP
AM=M-1
D=M
@SP
A=M-1
M=M-D
"""
    )

  def write_neg(self):
    self.file.write(
"""
@SP
A=M-1
M=-M
"""
    )

  def write_eq(self):
    self.file.write(
"""
@SP
AM=M-1
D=M
A=A-1
D=M-D
@EQ_TRUE_{diff}
D;JEQ
@SP
A=M-1
M=0
@EQ_END_{diff}
0;JMP
(EQ_TRUE_{diff})
@SP
A=M-1
M=-1
(EQ_END_{diff})
""".format_map({
  "diff": str(self.diff)
})
    )
    self.diff += 1

  def write_lt(self):
    self.file.write(
"""
@SP
AM=M-1
D=M
A=A-1
D=M-D
@LT_TRUE_{diff}
D;JLT
@SP
A=M-1
M=0
@LT_END_{diff}
0;JMP
(LT_TRUE_{diff})
@SP
A=M-1
M=-1
(LT_END_{diff})
""".format_map({
  "diff": str(self.diff)
})
    )
    self.diff += 1

  def write_gt(self):
    self.file.write(
"""
@SP
AM=M-1
D=M
A=A-1
D=M-D
@GT_TRUE_{diff}
D;JGT
@SP
A=M-1
M=0
@GT_END_{diff}
0;JMP
(GT_TRUE_{diff})
@SP
A=M-1
M=-1
(GT_END_{diff})
""".format_map({
  "diff": str(self.diff)
})
    )
    self.diff += 1

  def write_shiftleft(self):
    self.file.write(
"""
@SP
A=M-1
M=M<<
"""
    )

  def write_shiftright(self):
    self.file.write(
"""
@SP
A=M-1
M=M>>
"""
    )

  def write_and(sefl):
    sefl.file.write(
"""
@SP
M=M-1
A=M
D=M
@SP
A=M-1
M=M&D
"""
    )

  def write_or(self):
    self.file.write(
"""
@SP
M=M-1
A=M
D=M
@SP
A=M-1
M=M|D
"""
    )

  def write_not(self):
    self.file.write(
"""
@SP
A=M-1
M=!M
"""
    )

  def write_arithmetic(self, command: str) -> None:
    if command == "add":
      self.write_add()
    elif command == "sub":
      self.write_sub()
    elif command == "neg":
      self.write_neg()
    elif command == "eq":
      self.write_eq()
    elif command == "lt":
      self.write_lt()
    elif command == "and":
      self.write_and()
    elif command == "or":
      self.write_or()
    elif command == "gt":
      self.write_gt()
    elif command == "not":
      self.write_not()
    elif command == "shiftleft":
      self.write_shiftleft()
    elif command == "shiftright":
      self.write_shiftright()
    else:
      print("ERROR: 未知命令: " + command)

  def write_pop_temp(self, segment: str, index: int):
    self.file.write(
"""
@{segment}
D=A
@{index}
D=D+A
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
""".format_map({
  "segment": SEGMENT_TO_ADDRESS[segment],
  "index": index
})
    )

  def write_pop_latt(self, segment: str, index: int):
    self.file.write(
"""
@{segment}
D=M
@{index}
D=D+A
@R13
M=D
@SP
AM=M-1
D=M
@R13
A=M
M=D
""".format_map({
  "segment": SEGMENT_TO_ADDRESS[segment],
  "index": index
})
    )

  def write_pop_static(self, index: int):
    self.file.write(
"""
@SP
AM=M-1
D=M
@{file_name}.{index}
M=D
""".format_map({
  "file_name": self.input_filename,
  "index": index
})
    )

  def write_pop_pointer(self, index: int):
    choice = self.dis_or_dat(index)
    self.file.write(
"""
@SP
M=M-1
A=M
D=M
@{choice}
M=D
""".format_map({
  "choice": choice
})
    )

  def dis_or_dat(self, index: int):
    return{
      "0": "THIS",
      "1": "THAT"
    }[str(index)]

  def write_pop(self, segment: str, index: int) -> None:
    if segment in ["local", "argument", "this", "that"]:
      self.write_pop_latt(segment, index)
    elif segment == "temp":
      self.write_pop_temp(segment, index)
    elif segment == "static":
      self.write_pop_static(index)
    elif segment == "pointer":
      self.write_pop_pointer(index)

  def write_push_constant(self, value: int):
    self.file.write(
"""
@{val}
D=A
@SP
M=M+1
A=M-1
M=D
""".format_map({"val": value})
    )

  def write_push_latt(self, segment: str, index: int):
    self.file.write(
"""
@{segment}
D=M
@{index}
A=D+A
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format_map({
  "segment": SEGMENT_TO_ADDRESS[segment],
  "index": index
})
    )

  def write_push_static(self, index: int):
    self.file.write(
"""
@{file_name}.{index}
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format_map({
  "file_name": self.input_filename,
  "index": index
})
    )

  def write_push_pointer(self, index: int):
    choice = self.dis_or_dat(index)
    self.file.write(
"""
@{choice}
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format_map({
  "choice": choice
})
    )

  def write_push_temp(self, segment: str, index: int):
    self.file.write(
"""
@{segment}
D=A
@{index}
A=D+A
D=M
@SP
A=M
M=D
@SP
M=M+1
""".format_map({
  "segment": SEGMENT_TO_ADDRESS[segment],
  "index": index
})
    )

  def write_push(self, segment: str, index: int) -> None:
    if segment == "constant":
      self.write_push_constant(index)
    elif segment in ["local", "argument", "this", "that"]:
      self.write_push_latt(segment, index)
    elif segment == "temp":
      self.write_push_temp(segment, index)
    elif segment == "static":
      self.write_push_static(index)
    elif segment == "pointer":
      self.write_push_pointer(index)

  def write_push_pop(self, command: str, segment: str, index: int) -> None:
    if command == "push":
      self.write_push(segment, index)
    elif command == "pop":
      self.write_pop(segment, index)

  def write_label(self, label: str) -> None:
    self.file.write(
"""
({func}${label})
""".format_map({
  "func": self.curr_func,
  "label": label
})
    )

  def write_goto(self, label: str) -> None:
    match = """{func}${label}""".format_map({
      "func": self.curr_func,
      "label": label
    })

    self.file.write(
"""
@{match}
0;JMP
""".format_map({"match": match})
    )

  def write_goto_func(self, func: str) -> None:
    self.file.write(
"""
@{func}
0;JMP
""".format_map({"func": func})
    )

  def increment_func_runner(self, func_name: str):
    try:
      self.func_diff[func_name]+=1
    except KeyError:
      self.func_diff[func_name] = 0

  def write_if(self, label: str) -> None:
    match = """{func}${label}""".format_map({
      "func": self.curr_func,
      "label": label
    })

    self.file.write(
"""
@SP
M=M-1
A=M
D=M
@1
D=D+A
@{match}
D;JEQ
""".format_map({"match": match})
    )

  def write_function(self, function_name: str, n_vars: int) -> None:
    self.file.write(
"""({func_name})""".format_map({"func_name": function_name})
    )
    self.call_stack.append(function_name)
    self.curr_func = function_name
    for i in range(int(n_vars)):
      self.write_push_constant(0)

  def write_call(self, function_name: str, n_args: int) -> None:
    self.increment_func_runner(function_name)
    return_address = """{func_name}@ret.{func_diff}""".format_map({
      "func_name": function_name,
      "func_diff": self.func_diff[function_name]
    })
    self.file.write(

"""
@{return_address}
D=A
@SP
M=M+1
A=M-1
M=D
@LCL
D=M
@SP
M=M+1
A=M-1
M=D
@ARG
D=M
@SP
M=M+1
A=M-1
M=D
@THIS
D=M
@SP
M=M+1
A=M-1
M=D
@SP
D=M
@5
D=D-A
@{num_of_args}
D=D-A
@ARG
M=D
@SP
D=M
@LCL
M=D
""".format_map({
  "return_address": return_address,
  "num_of_args": str(n_args)
})
    )
    self.write_goto_func(function_name)
    self.file.write(
"""
({return_address})
""".format_map({"return_address": return_address})
    )

  def write_return(self) -> None:
    self.file.write(
"""
@LCL
D=M
@R13
M=D
@5
D=D-A
A=D
D=M
@R14
M=D
@SP
M=M-1
A=M
D=M
@ARG
A=M
M=D
@ARG
D=M
@SP
M=D+1
@R13
M=M-1
A=M
D=M
@THAT
M=D
@R13
M=M-1
A=M
D=M
@THIS
M=D
@R13
M=M-1
A=M
D=M
@ARG
M=D
@R13
M=M-1
A=M
D=M
@LCL
M=D
@R14
A=M
0;JMP
"""
    )
    self.call_stack.pop()
