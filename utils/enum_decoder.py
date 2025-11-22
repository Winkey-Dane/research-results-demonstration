import json

from ptypes.category import ModelCategory
from ptypes.data_type import DataType

def dict_to_model_info(dct: dict) -> dict:
    # category: 单个字符串
    if 'category' in dct:
        try:
            dct['category'] = ModelCategory(dct['category'])
        except ValueError:
            # 如果出现未知类型，保留原值，避免整个解析崩掉
            pass

    # input_type: 可能是字符串，也可能是列表
    if 'input_type' in dct:
        value = dct['input_type']
        try:
            if isinstance(value, list):
                dct['input_type'] = [DataType(v) for v in value]
            else:
                dct['input_type'] = [DataType(value)]
        except ValueError:
            # 出错就保留原始值
            dct['input_type'] = value

    # output_type: 同上
    if 'output_type' in dct:
        value = dct['output_type']
        try:
            if isinstance(value, list):
                dct['output_type'] = [DataType(v) for v in value]
            else:
                dct['output_type'] = [DataType(value)]
        except ValueError:
            dct['output_type'] = value

    return dct


def json_model_info_loads(s: str):
    return json.loads(s, object_hook=dict_to_model_info)

def json_dataset_info_loads(s):
    """自定义 JSON 解析逻辑"""
    return json.loads(s, object_hook=dict_to_dataset_info)

