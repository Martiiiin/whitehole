class Error(Exception):
    """
    Base class for exceptions in this module.
    """
    pass


class DataNotLoadedError(Error):
    def __init__(self, message):
        self.message = message


class DatasetLimitReached(Error):

    def __init__(self, message):
        self.message = message


class SymbolHasNoStaticDataError(Error):

    def __init__(self, message):
        self.message = message

