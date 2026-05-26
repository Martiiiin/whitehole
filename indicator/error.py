from error import Error


class IndicatorBadDefinition(Error):
    def __init__(self, message: str):
        super('Inconsistent indicator parameters: {}'.format(message))
