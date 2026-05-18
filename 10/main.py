import argparse
from pathlib import Path
import typing
from compilation import Compilation

type_to_label = {
  "KEYWORD": "keyword",
  "SYMBOL": "symbol",
  "INT_CONST": "integerConstant",
  "STRING_CONST": "stringConstant",
  "IDENTIFIER": "identifier",
}

def translate_file(input_file: typing.TextIO, output_file: typing.TextIO):
  Compilation(input_file, output_file)



if __name__ == "__main__" :
  import sys
  import os
  from pathlib import Path

  print("当前工作目录:", os.getcwd())
  print("传入的参数:", sys.argv)
  input_path = Path(sys.argv[1])
  print("解析后的路径:", input_path.resolve())
  print("是否存在:", input_path.exists())
  print("是否为目录:", input_path.is_dir())

  parser = argparse.ArgumentParser(description="处理输入文件路径")
  parser.add_argument(
    "input_file",
    type=Path,
    help="输入文件的路径"
  )

  args = parser.parse_args()
  input_path: Path = args.input_file

  if not input_path.exists():
    raise FileNotFoundError(f"输入文件不存在: {input_path}")

  if input_path.is_file():
    if input_path.suffix == ".jack":
      file_paths = [input_path]
    else:
      raise ValueError(f"输入文件必须是 .jack 文件，但得到: {input_path} (扩展名: {input_path.suffix})")
  else:
    file_paths = list(input_path.glob("*.jack"))
    if not file_paths:
      raise FileNotFoundError(f"目录中未找到任何 .jack文件: {input_path}")

  output_paths = []
  for p in file_paths:
    out_dir = p.parent / "My"
    out_dir.mkdir(exist_ok=True)
    output_paths.append(out_dir/f"{p.stem}.xml")

  for input_path, output_path in zip(file_paths, output_paths):
    with open(input_path, 'r') as input_file:
      with open(output_path, 'w') as output_file:
        translate_file(input_file, output_file)
