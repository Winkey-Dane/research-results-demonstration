from typing import NotRequired, Required, TypedDict

from ptypes.category import ModelCategory
from ptypes.data_type import DataType


class DatasetInfo(TypedDict):
    """数据集信息"""
    id: int  # 数据集ID
    name: Required[str]  # 数据集名称
    description: NotRequired[str] # 数据集描述
    category: Required[ModelCategory]  # 数据集类别
    type: Required[DataType]  # 数据集类型
    paths: Required[list[str]]  # 数据集内容访问路径

def dict_to_dataset_info(dct):
    """将字典中的字符串转换为枚举"""
    if 'category' in dct:
        dct['category'] = ModelCategory(dct['category'])
    if 'type' in dct:
        dct['type'] = DataType(dct['type'])
    return dct