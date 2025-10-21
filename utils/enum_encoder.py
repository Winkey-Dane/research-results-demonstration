import json
from enum import Enum

class EnumEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.value
        return super().default(obj)


def flask_jsonify_handler(obj):
    return obj.value if isinstance(obj, Enum) else str(obj)