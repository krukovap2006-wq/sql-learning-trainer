import os
import psycopg
from core import TASKS,grade
DSN=os.getenv('TRAINER_DSN','host=127.0.0.1 port=55423 dbname=trainer user=learner password=learner_pass')
def execute(query):
    with psycopg.connect(DSN,connect_timeout=3) as conn:
        with conn.cursor() as cur:
            cur.execute('SET TRANSACTION READ ONLY')
            cur.execute("SET LOCAL statement_timeout='800ms'")
            cur.execute("SET LOCAL lock_timeout='300ms'")
            cur.execute('SET LOCAL standard_conforming_strings=on')
        with conn.cursor(name='answer') as cur:
            cur.execute(query); rows=cur.fetchmany(201)
            if len(rows)>200:raise ValueError('Более 200 строк')
            return rows,len(cur.description)
def main():
    solved=set()
    print('students(id,name,department_id); departments(id,name); courses(id,name,credits); enrollments(student_id,course_id,grade)')
    while True:
        for i,t in enumerate(TASKS,1):print(i,t.title)
        print(f'Прогресс: {len(solved)}/8')
        try:
            n=int(input('Номер (0 — выход): '))
            if n==0:return
            if not 1<=n<=8:continue
            t=TASKS[n-1]; print(t.question); ok,rows=grade(t,input('SQL> '),execute)
            for row in rows:print(row)
            print('Верно!' if ok else 'Несовпадение')
            if ok:solved.add(n)
        except (ValueError,psycopg.Error) as e:print(e)
        except (EOFError,KeyboardInterrupt):return
if __name__=='__main__':main()
