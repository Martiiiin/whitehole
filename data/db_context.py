import threading
import psycopg2 as pg

DB_HOST = 'localhost'
DB_USER = 'postgres'
DB_PASS = 'jds'


class DBContext:

    def __init__(self):
        self._conn = pg.connect(host=DB_HOST, user=DB_USER, password=DB_PASS)

    def execute_sql(self, query: str):
        with self._conn:
            with self._conn.cursor() as curs:
                curs.execute(query)

    def close(self):
        self._conn.close()