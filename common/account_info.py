import MetaTrader5 as mt5


class AccountInfo:

    @property
    def equity(self):
        return mt5.account_info().equity

    @property
    def free_margin(self):
        return mt5.account_info().margin_free
