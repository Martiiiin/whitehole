import json

from common.ai_client import AILLMClient
from common.chart import Chart
from common.enumerations import AIClientRole
from indicator.stochastic import Stochastic
from model.position import Position
from trading_signal.ai_trigger import PositionManager, PositionManagerDecision

managing_prompt_header = """
You are cooperating in a forex trading program. Your job is to optimally manage an opened position given some minimalistic data. The data provided to make a decision will be provided later in a json delimited by ```
Here is a description of the data json:
- @symbol: Symbol traded
- @position: Position type.
- @mainPrices: Last {points_main_tf} points of the main timeframe considered ({main_tf} bars).
- @mainSCH: Last {points_main_sch} points of a Stochastic-{main_sch_period} oscillator of the main timeframe.
- @minorPrices: Last {points_minor_tf} points of the minor timeframe ({minor_tf} bars).
- @minorSCH: Last {points_minor_sch} points of a Stochastic-{minor_sch_period} oscillator of the minor timeframe.

Your decision must be encoded in json format, consisting of 3 properties:
- action: Action to take. Valid values are KEEP, CLOSE, CHANGE_SL and CHANGE_TP
- sl: The value the Stop Loss should be changed to. Informed when action=CHANGE_SL, null otherwise
- tp: The value the Take Profit should be changed to. Informed when action=CHANGE_TP, null otherwise

Steps you should follow:
1. Analyze the provided data.
2. Make a decision, with perspectives on the main timeframe. The minor is used mainly for timing purposes.
3. Generate the decision json. DO NOT output anything for the intermediate steps. The output must consist ONLY of the decision json
"""


def build_prompt(points_main_tf: int, points_minor_tf: int,
                 points_main_sch: int, points_minor_sch: int,
                 main_sch_period: int, minor_scr_period: int,
                 main_tf: str, minor_tf: str):
    return managing_prompt_header.format(points_main_tf=points_main_tf, points_minor_tf=points_minor_tf,
                                         points_main_sch=points_main_sch, points_minor_sch=points_minor_sch,
                                         main_sch_period=main_sch_period, minor_scr_period=minor_scr_period,
                                         main_tf=main_tf, minor_tf=minor_tf)


class AIPositionManager(PositionManager):

    def __init__(self, main_tf_chart: Chart, minor_tf_chart: Chart,
                 main_tf_sch: Stochastic, minor_tf_sch: Stochastic,
                 ai_client: AILLMClient):
        self._main_tf_chart = main_tf_chart
        self._minor_tf_chart = minor_tf_chart
        self._main_tf_sch = main_tf_sch
        self._minor_tf_sch = minor_tf_sch
        self._ai_client = ai_client
        self._points_main_sch = 20
        self._points_minor_sch = 20

    def determine_action(self, current_position: Position) -> PositionManagerDecision:
        data_dict_managing = {
            'symbol': self._main_tf_chart.symbol.name,
            'position': current_position.type.name,
            'sl': current_position.sl,
            'tp': current_position.tp,
            'mainPrices': self._main_tf_chart.closing_prices.values.tolist(),
            'mainSCH': self._main_tf_sch.values.iloc[-self._points_main_sch:].tolist(),
            'minorPrices': self._minor_tf_chart.closing_prices.values.tolist(),
            'minorSCH': self._minor_tf_sch.values.iloc[-self._points_minor_sch:].tolist()
        }

        json_part = '```\n' + json.dumps(data_dict_managing) + '\n```'
        prompt_header = build_prompt(len(self._main_tf_chart.data), len(self._minor_tf_chart.data),
                                     self._points_main_sch, self._points_minor_sch,
                                     self._main_tf_sch.period, self._minor_tf_sch.period,
                                     self._main_tf_chart.timeframe.freq_str, self._minor_tf_chart.timeframe.freq_str)

        prompt = prompt_header + json_part

        response = self._ai_client.get_completions(prompt, AIClientRole.USER).replace('```', '').replace('json', '')

        return json.loads(response, object_hook=lambda d: PositionManagerDecision(d))
