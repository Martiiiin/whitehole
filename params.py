from enum import Enum
from typing import Dict
import json


class ParamLabel(Enum):
    TOP_TAIL_LENGTH_LE = 'top_tail_length_le'
    BOTTOM_TAIL_LENGTH_GE = 'bottom_tail_length_ge'
    TP_SL_RATIO = 'tp_sl_ratio'
    RISK_PCT = 'risk_pct'
    MA_PERIOD = 'ma_period'
    SYMBOLS = 'symbols'
    TIMEFRAME = 'timeframe'


class Params:
    _params_dict: Dict[str, object]

    def __init__(self, file_path):
        with open(file_path) as f:
            self._params_dict = json.load(f)

    def get_param_else(self, label: ParamLabel, default):
        return self._params_dict.get(label.value, default)

    def get_param_else_error(self, label: ParamLabel, error):
        if label.value not in self._params_dict.keys():
            raise error
        return self._params_dict.get(label.value)

    def __repr__(self):
        return self._params_dict.__repr__()
