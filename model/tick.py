import pandas as pd

from common.enumerations import TickPriceType


class Tick:
    def __init__(self, time, ask, bid):
        self.time = time
        self.ask = ask
        self.bid = bid

    @staticmethod
    def from_single_row_dataframe(tick_as_df: pd.DataFrame):
        return Tick(pd.Timestamp.fromtimestamp(tick_as_df.index[0])
                    , tick_as_df.iloc[0][TickPriceType.BID.value]
                    , tick_as_df.iloc[0][TickPriceType.ASK.value])

    def __repr__(self):
        return 'Tick(time={}, ask={}, bid={})'.format(self.time, self.ask, self.bid)
