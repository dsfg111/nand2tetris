import typing
import command

class Parser:
  def __init__(self, input_file: typing.TextIO) -> None:
    self.file = input_file
    self.command = None
    self.has_more = True

  def has_more_commands(self) -> bool:
    return self.has_more

  def advance(self) -> None:
    try:
      line = next(self.file)
      while not command.sanitize(line).strip():
        line = next(self.file)
      self.command = command.Command(line)
    except StopIteration:
      self.has_more = False

  def command_type(self) -> str:
    return self.command.type

  def arg1(self) -> str:
    return self.command.arg1

  def arg2(self) -> str:
    return self.command.arg2

