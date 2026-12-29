import unittest,sqlite3
from pathlib import Path
from decimal import Decimal
from core import *
class Tests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:'); self.db.executescript(Path('schema.sql').read_text(encoding='utf8'))
    def tearDown(self):self.db.close()
    def execute(self,q):
        c=self.db.execute(q);return c.fetchall(),len(c.description)
    def test_catalog(self):
        expected=[[('Анна',),('Иван',),('Ольга',),('Максим',),('Анна',),('Лев',)],[('Анна',),('Иван',)],[(6,'Лев'),(5,'Анна'),(4,'Максим'),(3,'Ольга'),(2,'Иван'),(1,'Анна')],[(8,)],[('Анна','ИТ'),('Иван','ИТ'),('Ольга','Экономика'),('Максим','Экономика'),('Анна','Математика'),('Лев','Математика')],[(1,3),(2,2),(3,3)],[(3,),(6,)],[(1,3),(3,3)]]
        for t,e in zip(TASKS,expected):
            with self.subTest(t=t.title):self.assertTrue(equal_rows(self.execute(t.sql),(e,len(e[0])),t.ordered));self.assertTrue(grade(t,t.sql,self.execute)[0])
    def test_distinct(self):self.assertFalse(grade(TASKS[0],'SELECT DISTINCT name FROM students',self.execute)[0])
    def test_order(self):self.assertFalse(grade(TASKS[2],'SELECT id,name FROM students ORDER BY id ASC',self.execute)[0])
    def test_permutation(self):self.assertTrue(equal_rows(([(1,),(2,)],1), ([(2,),(1,)],1)))
    def test_width(self):self.assertFalse(equal_rows(([],1),([],2)))
    def test_null(self):self.assertFalse(equal_rows(([(None,)],1),([('NULL',)],1)))
    def test_number(self):self.assertTrue(equal_rows(([(Decimal('4.0'),)],1), ([(4,)],1)))
    def test_bool(self):self.assertFalse(equal_rows(([(True,)],1), ([(1,)],1)))
    def test_filter(self):self.assertFalse(grade(TASKS[1],'SELECT name FROM students',self.execute)[0])
    def test_empty(self):self.assertFalse(grade(TASKS[0],'SELECT name FROM students WHERE id=0',self.execute)[0])
    def test_allowed(self):self.assertEqual(validate('SELECT name FROM students;'),'SELECT name FROM students')
    def test_write(self):
        for q in ['DELETE FROM students','SELECT 1; SELECT 2','SELECT pg_sleep(1)','SELECT * FROM pg_catalog','SELECT 1 -- x']:
            with self.subTest(q=q),self.assertRaises(ValueError):validate(q)
    def test_length(self):
        with self.assertRaises(ValueError):validate('SELECT '+ '1'*4000)
    def test_tokens(self):
        with self.assertRaises(ValueError):validate('SELECT '+','.join(['1']*300))
if __name__=='__main__':unittest.main()
