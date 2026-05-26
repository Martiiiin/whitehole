from common.enumerations import Symbol


class SymbolStaticTradingInfo:

    def __init__(self, symbol: Symbol, margin_pctg: float, contract_size: int, contracts_min: float, commision: float):
        """
        Static information for a specific symbol
        margin_pctg: The margin for trading this asset (percentage of the operation that the trader commits)
        contract_size: The size of a contract (in units of base currency)
        contracts_min: Minimum amount of contracts allowed for a single operation
        commision: Commision per contract (in units of base currency)
        """
        self._symbol = symbol
        self._margin_pctg = margin_pctg
        self._contract_size = contract_size
        self._contracts_min = contracts_min
        self._commision = commision

        self._margin = self._margin_pctg / 100

    @property
    def margin_pctg(self) -> float:
        return self._margin_pctg

    @property
    def contract_size(self) -> int:
        return self._contract_size

    @property
    def contracts_min(self) -> float:
        return self._contracts_min

    @property
    def commision(self) -> float:
        return self._commision

    @property
    def margin(self) -> float:
        """
        Margin in x/1
        """
        return self._margin
