import re
from typing import List

from mineru_html.constants import ITEM_ID_ATTR


def get_all_item_ids(input_str: str) -> List[int]:
    pattern = f'\\s{ITEM_ID_ATTR}="(\\d+)"'
    matches = re.findall(pattern, input_str)
    if not matches:
        return []
    try:
        return [int(match) for match in matches]
    except ValueError as e:
        raise ValueError(f'Failed to convert item_id to int: {e}') from e


def build_dummy_response(item_ids: List[int], response_format: str) -> str:
    if len(item_ids) == 0:
        return '' if response_format == 'compact' else '{}'
    str_pieces = [] if response_format == 'compact' else ['{']
    for item_idx in range(len(item_ids)):
        if response_format == 'compact':
            str_pieces.append(f'{item_ids[item_idx]}other')
        else:
            if item_idx == len(item_ids) - 1:
                str_pieces.append(f' "{item_ids[item_idx]}":"other"' + '}')
            else:
                str_pieces.append(f' "{item_ids[item_idx]}":"other",')
    return ''.join(str_pieces)
