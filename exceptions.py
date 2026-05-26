from params import ParamLabel


class ParamsFilePathNotProvided(Exception):
    def __init__(self, message: str = 'A path to the params json file has not been provided. '
                                      'Provide it using the -p option'):
        self.message = message
        super().__init__(message)


class ParamNotFound(Exception):
    def __init__(self, param_label: ParamLabel):
        self.param_label = param_label
        super().__init__('Parameter ' + param_label.value + ' has not been defined')
