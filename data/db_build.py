from data.db_context import DBContext

# Utils
from common.logger_factory import LoggerFactory


logger = LoggerFactory.get_logger('DB build')


class DBBuilder:

    def __init__(self):
        self._context = DBContext()

    def build(self):
        self.create_tables()
        self._context.close()

    def create_tables(self):
        self.create_table_order()
        self.create_table_order_indicator_signal()
        self.create_table_ois_params()

    def create_table_order(self):
        self._context.execute_sql('DROP TABLE IF EXISTS public.order CASCADE;')
        create_table_order_query = '''CREATE TABLE public.order (
                                        id serial PRIMARY KEY,
                                        ticket varchar(9),
                                        symbol varchar(3),
                                        timestamp_ms integer,
                                        price numeric(12, 5),
                                        volume numeric(4, 2),
                                        sl numeric(12, 5),
                                        tp numeric(12, 5),
                                        profit numeric (8, 2),
                                        commision numeric (8, 2),
                                        swap numeric (8, 2));
                                        '''
        self._context.execute_sql(create_table_order_query)
        logger.info('TABLE order CREATED')

    def create_table_order_indicator_signal(self):
        self._context.execute_sql('DROP TABLE IF EXISTS public.order_indicator_signal CASCADE;')
        create_table_order_query = '''CREATE TABLE public.order_indicator_signal (
                                        id serial PRIMARY KEY,
                                        order_id integer REFERENCES public.order (id),
                                        symbol varchar(3),
                                        indicator varchar(12),
                                        timeframe varchar(3),
                                        label varchar(12),
                                        trading_signal varchar(4));
                                        '''
        self._context.execute_sql(create_table_order_query)
        logger.info('TABLE order_indicator_signal CREATED')

    def create_table_ois_params(self):
        self._context.execute_sql()('DROP TABLE IF EXISTS public.ois_params;')
        create_table_order_query = '''CREATE TABLE public.ois_params (
                                        ois_id integer REFERENCES public.order_indicator_signal (id),
                                        param VARCHAR(24),
                                        value real);
                                        '''
        self._context.execute_sql(create_table_order_query)
        logger.info('TABLE ois_params CREATED')
