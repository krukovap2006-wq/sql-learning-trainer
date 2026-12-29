import re
from collections import Counter
from decimal import Decimal
from dataclasses import dataclass
@dataclass(frozen=True)
class Task:
    title:str
    question:str
    sql:str
    ordered:bool=False
TASKS=[Task('Выборка','Имена всех студентов','SELECT name FROM students'),Task('Фильтрация','Имена студентов кафедры 1','SELECT name FROM students WHERE department_id=1'),Task('Сортировка','id, name по убыванию id','SELECT id,name FROM students ORDER BY id DESC',True),Task('Агрегат','Число записей на курсы','SELECT count(*) FROM enrollments'),Task('JOIN','Имя студента и кафедра','SELECT s.name,d.name FROM students s JOIN departments d ON s.department_id=d.id'),Task('GROUP BY','course_id и число записей','SELECT course_id,count(*) FROM enrollments GROUP BY course_id'),Task('NULL','student_id без оценки','SELECT student_id FROM enrollments WHERE grade IS NULL'),Task('HAVING','course_id и число записей не менее 3','SELECT course_id,count(*) FROM enrollments GROUP BY course_id HAVING count(*)>=3')]
WORDS=set('select distinct from where order by asc desc count sum avg min max join inner left outer on group having as and or not is null in between like limit offset students departments courses enrollments id name department_id student_id course_id grade credits s d c e n total true false'.split())
TOKEN=re.compile(r"'(?:[^']|'')*'|[A-Za-z_][A-Za-z_0-9]*|\d+(?:\.\d+)?|[(),.*+/<>=!%-]")
def validate(q):
    q=q.strip()
    if not q or len(q)>4000: raise ValueError('Длина SQL')
    if q.endswith(';'): q=q[:-1].rstrip()
    if any(x in q for x in (';','--','/*','*/','\\','"','$')): raise ValueError('Запрещенный синтаксис')
    tokens=[]; pos=0
    while pos<len(q):
        if q[pos].isspace(): pos+=1; continue
        m=TOKEN.match(q,pos)
        if not m: raise ValueError('Недопустимый символ')
        t=m.group(); tokens.append(t); pos=m.end()
        if t[0].isalpha() or t[0]=='_':
            if t.lower() not in WORDS: raise ValueError('Недопустимое слово: '+t)
    if not tokens or tokens[0].lower()!='select' or len(tokens)>500: raise ValueError('Только SELECT до 500 токенов')
    return q
def cell(x):
    if x is None:return ('null',None)
    if isinstance(x,bool):return ('bool',x)
    if isinstance(x,(int,float,Decimal)):return ('number',Decimal(str(x)))
    return ('text',str(x))
def equal_rows(a,b,ordered=False):
    ar,ac=a; br,bc=b
    if ac!=bc:return False
    x=[tuple(map(cell,r)) for r in ar]; y=[tuple(map(cell,r)) for r in br]
    return x==y if ordered else Counter(x)==Counter(y)
def grade(task,q,execute):
    actual=execute(validate(q)); expected=execute(task.sql)
    return equal_rows(actual,expected,task.ordered),actual[0]
