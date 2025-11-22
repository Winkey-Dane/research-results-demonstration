from typing import NotRequired, Required, TypedDict

from ptypes.category import ModelCategory
from ptypes.data_type import DataType


class ModelInfo(TypedDict):
    """模型信息"""
    id: int  # 模型ID
    name: Required[str]  # 模型名称
    description: NotRequired[str] # 模型描述
    category: Required[ModelCategory]  # 模型类别
    remote_api: NotRequired[str] # 模型远程API
    input_type: Required[DataType] # 模型输入数据类型
    output_type: Required[DataType] # 模型输出数据类型
    dataset_id: Required[list[int]] # 模型所使用的数据集ID列表（存在一个模型对应多个数据集）


def dict_to_model_info(dct):
    if 'category' in dct:
        dct['category'] = ModelCategory(dct['category'])

    if 'input_type' in dct:
        value = dct['input_type']
        if isinstance(value, list):
            dct['input_type'] = [DataType(v) for v in value]
        else:
            dct['input_type'] = [DataType(value)]  # 或直接 DataType(value)，看你 ModelInfo 的定义

    if 'output_type' in dct:
        value = dct['output_type']
        if isinstance(value, list):
            dct['output_type'] = [DataType(v) for v in value]
        else:
            dct['output_type'] = [DataType(value)]

    return dct

# def dict_to_model_info(dct):
#     """将字典中的字符串转换为枚举"""
#     if 'category' in dct:
#         dct['category'] = ModelCategory(dct['category'])
#     if 'input_type' in dct:
#         dct['input_type'] = DataType(dct['input_type'])
#     if 'output_type' in dct:
#         dct['output_type'] = DataType(dct['output_type'])
#     return dct