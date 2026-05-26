import pandas as pd
from typing import Dict, Optional

from common.enumerations import TimeFrame, Symbol, TickPriceType
from common.logger_factory import LoggerFactory
from model.tick import Tick


logger = LoggerFactory.get_logger('SymbolDataContainer')


class SymbolDataContainer:

    def __init__(self, symbol: Symbol, bars_per_timeframe: Dict[TimeFrame, int]):
        """
        This class serves as a container for all the data related to a specific symbol in the
        historic data service. It has methods to load tick data and generate bar charts.
        """
        self._symbol = symbol
        self._bars_per_timeframe = bars_per_timeframe
        self._tick_data: Optional[pd.DataFrame] = None
        self._bar_data: Dict[TimeFrame, pd.DataFrame] = {}
        self._current_time: Optional[pd.Timestamp] = None
        self._min_ts: Optional[pd.Timestamp] = None
        self._max_ts: Optional[pd.Timestamp] = None
        self._last_tick = Optional[Tick]
        self._last_day = None

    @property
    def tick_data(self) -> pd.DataFrame:
        return self._tick_data

    @tick_data.setter
    def tick_data(self, tick_data: pd.DataFrame):
        self._tick_data = tick_data
        self._min_ts = self._tick_data.index[0]
        self._max_ts = self._tick_data.index[-1]
        self._set_starting_time()

    @property
    def bar_data(self) -> Dict[TimeFrame, pd.DataFrame]:
        return self._bar_data

    @bar_data.setter
    def bar_data(self, bar_data: Dict[TimeFrame, pd.DataFrame]):
        self._bar_data = bar_data

    @property
    def current_time(self) -> pd.Timestamp:
        return self._current_time

    @current_time.setter
    def current_time(self, current_time: pd.Timestamp):
        self._current_time = current_time
        # Set last_tick associated with current_time
        last_tick_indx = self._tick_data.index.get_loc(current_time, method='pad')
        last_tick_as_df = self._tick_data.iloc[[last_tick_indx]]
        self._last_tick = Tick(last_tick_as_df.index[0], last_tick_as_df[TickPriceType.ASK.value][0],
                               last_tick_as_df[TickPriceType.BID.value][0])
        if self._last_day != current_time.day:
            logger.info('Current day {}'.format(current_time.day))
        self._last_day = current_time.day

    @property
    def min_ts(self) -> pd.Timestamp:
        return self._min_ts

    @property
    def max_ts(self) -> pd.Timestamp:
        return self._max_ts

    def _set_starting_time(self):
        """
        This method does the initialization of the buffer.
        """
        timestamps = []
        for tf, num_bars in self._bars_per_timeframe.items():
            self.reload_bar_buffer(tf, buffer_size=10000)
            timestamps.append(self._bar_data.get(tf).index[num_bars])

        self.current_time = max(timestamps)

    def get_last_bars(self, timeframe: TimeFrame, num_bars: int):
        """
        Gets last "num_bars" bars from the starting time. It no reference time has been set, it
        autosets the starting time so that the first "num_bars" of the dataset fall right
        behind it.
        """
        if self._bar_data.get(timeframe) is None:
            raise BufferError('The buffer for timeframe {} has not been initialized for symbol {}'
                              .format(timeframe, self._symbol))

        if not self._buffer_includes_time(timeframe, self._current_time):
            self.reload_bar_buffer(timeframe, start_time=self._current_time, bars_behind=num_bars + 1,
                                   buffer_size=10000)

        bar_data = self._bar_data.get(timeframe)

        # interval boundaries
        last_bar = None
        if self._current_time in bar_data.index:
            b = bar_data.index.get_loc(self._current_time)  # use bisect!!
        else:
            b = bar_data.index.get_loc(
                self._buffer_bartime_le(timeframe, self._current_time)
            )
            last_bar = self._get_ongoing_bar(timeframe, self._current_time)

        a = max(0, b - num_bars + (0 if last_bar is None else 1))
        bars = bar_data.iloc[a:b]

        return bars if last_bar is None else pd.concat((bars, last_bar))

    def reload_bar_buffer(self, timeframe: TimeFrame, buffer_size=1000, start_time: pd.Timestamp = None, bars_behind=5):
        """
        Loads the bar buffer using previously loaded tick_data.
        If start_time is not specified, it generates the bars starting from the start of tick_data,
        otherwise, it starts from start_time, but generates a number of bars_behind that time (used
        to prevent charts from abruptly losing past bars when time advances and buffer refreshes (also
        for extensions when computing things like moving averages).
        """

        rear_bars = None
        if start_time is not None:
            if start_time > self._max_ts:
                raise ValueError('start_time exceeds maximum available time for symbol {}'.format(self._symbol.name))
            b = pd.DatetimeIndex([start_time]).to_frame().resample(timeframe.freq_str).min().index[0]
            rear_bars = self._get_rear_buffer_bars(timeframe, b, bars_behind)
        else:
            b = self._min_ts

        num_bars_front = buffer_size - (0 if rear_bars is None else len(rear_bars))
        front_bars = self._get_front_buffer_bars(timeframe, b, num_bars_front)

        self._bar_data[timeframe] = front_bars if rear_bars is None else pd.concat((rear_bars, front_bars))

    def _get_front_buffer_bars(self, timeframe: TimeFrame, b: pd.Timestamp, num_bars: int):
        """
        Gets the bars from start_time, INCLUDING the one which start_time belongs to (in reload_buffer_bars)
        """
        final_time = self._max_ts
        dataframes = []
        cum_len = 0
        num_bars_to_complete = num_bars
        keep_going = True
        while keep_going:
            c = b + pd.Timedelta(timeframe.duration_as_seconds_timestamp, 'sec') * num_bars_to_complete
            time_slice = slice(b, c if c <= final_time else None)
            batch = (self._tick_data[TickPriceType.BID.value].loc[time_slice]
                     .resample(timeframe.freq_str).ohlc().dropna())
            cum_len += len(batch)
            if len(batch) > 0:
                dataframes.append(batch)
            b = (c if self._timestamp_is_present(c)
                 else self._next_available_timestamp(c))

            num_bars_to_complete = num_bars - cum_len
            keep_going = b is not None and (num_bars_to_complete > 0 and b <= final_time)
        return pd.concat(dataframes)

    def _get_rear_buffer_bars(self, timeframe: TimeFrame, b: pd.Timestamp, num_bars: int):
        """
        Gets the bars strictly before start_time (in reload_buffer_bars)
        """
        start_time = self._tick_data.index[0]
        dataframes = []
        cum_len = 0
        num_bars_to_complete = num_bars
        keep_going = True
        while keep_going:
            a = b - pd.Timedelta(timeframe.duration_as_seconds_timestamp, 'sec') * num_bars_to_complete
            time_slice = slice(a, b)
            batch = self._tick_data[TickPriceType.BID].loc[time_slice].resample(timeframe.freq_str).ohlc().dropna()
            cum_len += len(batch)
            if len(batch) > 0:
                dataframes.append(batch)
            b = (a if self._timestamp_is_present(a)
                 else self._previous_available_timestamp(a))

            num_bars_to_complete = num_bars - cum_len
            keep_going = b is not None and (num_bars_to_complete > 0 and a > start_time)
        dataframes.reverse()
        result = pd.concat(dataframes)
        return result

    def _timestamp_is_present(self, ts: pd.Timestamp) -> bool:
        """
        Returns True if ts is present (exactly as ts) in tick_data index
        """
        return ts in self._tick_data.index

    def _previous_available_timestamp(self, ts: pd.Timestamp) -> pd.Timestamp:
        previous_timestamps = self._tick_data.index[self._tick_data.index < ts]
        return previous_timestamps[0] if len(previous_timestamps) > 0 else None

    def _next_available_timestamp(self, ts: pd.Timestamp) -> pd.Timestamp:
        """
        Returns the next (immediatly in greater) timestamp in tick_data.index to ts
        """
        next_timestamps = self._tick_data.index[self._tick_data.index > ts]
        return next_timestamps[0] if len(next_timestamps) > 0 else None

    def _buffer_includes_time(self, timeframe: TimeFrame, ts: pd.Timestamp) -> bool:
        """
        Returns True if the range of the buffer for the specified timeframe includes ts
        """
        buffer_ts = self._bar_data[timeframe].index
        ts_freq_adj = pd.DatetimeIndex([ts]).to_frame().resample(timeframe.freq_str).min().index[0]
        return buffer_ts[0] <= ts_freq_adj <= buffer_ts[-1]

    def _buffer_bartime_le(self, timeframe: TimeFrame, ts: pd.Timestamp):
        """
        Returns the closest lower or equal bartime in buffer to ts
        """
        bartime = self._bar_data[timeframe].index.asof(ts)
        if pd.notna(bartime):
            return bartime
        raise ValueError('The time provided exceeds the minimum found in the bar dataset')

    def _get_ongoing_bar(self, timeframe: TimeFrame, ts: pd.Timestamp):
        """
        Gets the ongoing bar from tick_data up to ts (from the start of the bar to ts, inclusive),
        thus, the tick corresponding to ts will constitute the closing price of the bar.
        Returns none if ts matches the beggining time of a bar
        """
        last_bar_time = self._bar_data[timeframe].index.asof(ts)
        if last_bar_time == ts:
            return None
        ts_inclusive = ts + pd.Timedelta(1, 'ms')
        return (self._tick_data[TickPriceType.BID.value].loc[last_bar_time:ts_inclusive]
                .resample(timeframe.freq_str).ohlc().dropna())

    @property
    def last_tick(self):
        return self._last_tick

    def __repr__(self):
        return 'Data container for symbol {}'.format(self._symbol.name)
