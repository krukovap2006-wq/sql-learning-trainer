import unittest
import psycopg
from app import execute,DSN
from core import TASKS,equal_rows,grade,validate

EXPECTED = (
    [('Анна',), ('Иван',), ('Ольга',), ('Максим',), ('Анна',), ('Лев',)],
    [('Анна',), ('Иван',)],
    [(6, 'Лев'), (5, 'Анна'), (4, 'Максим'), (3, 'Ольга'), (2, 'Иван'), (1, 'Анна')],
    [(8,)],
    [('Анна', 'ИТ'), ('Иван', 'ИТ'), ('Ольга', 'Экономика'), ('Максим', 'Экономика'),
     ('Анна', 'Математика'), ('Лев', 'Математика')],
    [(1, 3), (2, 2), (3, 3)],
    [(3,), (6,)],
    [(1, 3), (3, 3)],
)
class Integration(unittest.TestCase):
    def test_catalog(self):
        self.assertEqual(len(TASKS), len(EXPECTED))
        for task, expected in zip(TASKS, EXPECTED):
            with self.subTest(task=task.title):
                self.assertTrue(equal_rows(execute(task.sql), (expected, len(expected[0])), task.ordered))
                self.assertTrue(grade(task, task.sql, execute)[0])
    def test_limit(self):
        with self.assertRaises(ValueError):execute('SELECT generate_series(1,201)')
    def test_write(self):
        with psycopg.connect(DSN) as c:
            with self.assertRaises(psycopg.Error):c.execute('DELETE FROM students')
            c.rollback()
    def test_timeout(self):
        with self.assertRaises(psycopg.errors.QueryCanceled):execute('SELECT pg_sleep(2)')
    def test_read(self):self.assertEqual(execute('SELECT count(*) FROM students')[0],[(6,)])
    def test_role_permissions(self):
        with psycopg.connect(DSN) as conn:
            row = conn.execute("""
                SELECT current_user, current_setting('transaction_read_only'),
                    has_table_privilege('students','SELECT'),
                    has_table_privilege('students','INSERT'),
                    has_table_privilege('students','UPDATE'),
                    has_table_privilege('students','DELETE'),
                    has_schema_privilege('public','CREATE')
            """).fetchone()
            self.assertEqual(row, ('learner', 'on', True, False, False, False, False))

    def test_input_policy(self):
        for query in ('UPDATE students SET name = id', 'DELETE FROM students', 'CREATE TABLE demo (id int)'):
            with self.subTest(query=query), self.assertRaises(ValueError):
                validate(query)
if __name__=='__main__':unittest.main()
