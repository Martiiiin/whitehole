import logging


class LoggerFactory:

    @staticmethod
    def get_logger(module_name):
        _logger = logging.getLogger(module_name)
        _logger.setLevel(logging.INFO)

        _stream_handler = logging.StreamHandler()
        _formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        _stream_handler.setFormatter(_formatter)
        _stream_handler.setLevel(logging.INFO)

        _logger.addHandler(_stream_handler)
        return _logger

