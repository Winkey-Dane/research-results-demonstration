import json

from ptypes.category import ModelCategory
from ptypes.data_type import DataType

def dict_to_model_info(dct):
    """将字典中的字符串转换为枚举"""
    if 'category' in dct:
        dct['category'] = ModelCategory(dct['category'])
    if 'input_type' in dct:
        dct['input_type'] = DataType(dct['input_type'])
    if 'output_type' in dct:
        dct['output_type'] = DataType(dct['output_type'])
    return dct

def json_model_info_loads(s):
    """自定义 JSON 解析逻辑"""
    return json.loads(s, object_hook=dict_to_model_info)

def dict_to_dataset_info(dct):
    """将字典中的字符串转换为枚举"""
    if 'category' in dct:
        dct['category'] = ModelCategory(dct['category'])
    if 'type' in dct:
        dct['type'] = DataType(dct['type'])
    return dct

def json_dataset_info_loads(s):
    """自定义 JSON 解析逻辑"""
    return json.loads(s, object_hook=dict_to_dataset_info)

