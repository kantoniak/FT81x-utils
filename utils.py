from enum import Enum
from typing import Iterable, Tuple

class FT81xBitmapLayout(Enum):
  L1 = 1
  L2 = 17
  L4 = 2
  L8 = 3


def change_bit_depth(image_data: Iterable[int], target_bit_depth: int) -> Iterable[int]:
  bit_depth_converter = None
  match target_bit_depth:
    case 1:
      bit_depth_converter = lambda x: 1 if x > 0 else 0
    case 2:
      bit_depth_converter = lambda x: (x * 3 + 129) >> 8
    case 4:
      bit_depth_converter = lambda x: (x * 15 + 135) >> 8
    case 8:
      bit_depth_converter = lambda x: x
  
  if not bit_depth_converter:
    raise ValueError(f'No bit depth converter for {target_bit_depth}-bit depth')
  
  return map(bit_depth_converter, image_data)


def join_to_bytes(data: Iterable[int], bit_depth: int) -> Tuple[Iterable[int], int]:
  data_list = list(data)
  data_length = len(data_list)
  
  if bit_depth == 1:
    if data_length % 8 > 0:
      to_pad = 8 - (data_length % 8)
      data_list.extend([0] * to_pad)
      data_length += to_pad

    bytes = list()
    i = 0
    while i < data_length:
      bytes.append(
        data_list[i+0] << 7 |
        data_list[i+1] << 6 |
        data_list[i+2] << 5 |
        data_list[i+3] << 4 |
        data_list[i+4] << 3 |
        data_list[i+5] << 2 |
        data_list[i+6] << 1 |
        data_list[i+7])
      i += 8
    
    return (bytes, int(data_length/8))
  
  if bit_depth == 2:
    if data_length % 4 > 0:
      to_pad = 4 - (data_length % 4)
      data_list.extend([0] * to_pad)
      data_length += to_pad

    bytes = list()
    i = 0
    while i < data_length:
      bytes.append(
        data_list[i+0] << 6 |
        data_list[i+1] << 4 |
        data_list[i+2] << 2 |
        data_list[i+3])
      i += 4
    
    return (bytes, int(data_length/4))

  if bit_depth == 4:
    if data_length % 2 == 1:
      data_list.append(0)
      data_length += 1

    bytes = list()
    i = 0
    while i < data_length:
      bytes.append(data_list[i] << 4 | data_list[i+1])
      i += 2
    
    return (bytes, int(data_length/2))

  if bit_depth == 8:
    return (data_list, data_length)
  
  raise ValueError("Supported bit depths are 4 and 8")


def render_byte_list(bytes: Iterable[int], byte_columns: int, indent_spaces: int = 2) -> str:
  output = " "*(indent_spaces-1)
  
  column = 0
  for byte in bytes:
    if column == byte_columns:
      output += "\n" + " "*(indent_spaces-1)
      column = 0
    column += 1
    output += f" {byte:#0{4}X},"

  return output.replace('X', 'x')


def bit_depth_to_l_layout(bit_depth: int) -> FT81xBitmapLayout:
  layout = None
  match bit_depth:
    case 1:
      layout = FT81xBitmapLayout.L1
    case 2:
      layout = FT81xBitmapLayout.L2
    case 4:
      layout = FT81xBitmapLayout.L4
    case 8:
      layout = FT81xBitmapLayout.L8
  
  if not layout:
    raise ValueError('No matching bitmap layout')
  
  return layout